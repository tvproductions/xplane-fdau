"""Validate local xplane-fdau release artifacts without publishing them."""

from __future__ import annotations

import argparse
import ast
import base64
import csv
import hashlib
import io
import json
import re
import stat
import tarfile
import tomllib
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "xplane_fdau"
SOURCE_ROOT = ROOT / "src" / PACKAGE
PROJECT = "xplane-fdau"
RELEASE_VERSION = "0.1.0"


class ReleaseError(ValueError):
    """Report a local release-contract violation."""


@dataclass(frozen=True)
class ReleaseArtifacts:
    """Name and digest evidence for a validated artifact pair."""

    wheel: Path
    sdist: Path
    wheel_sha256: str
    sdist_sha256: str


def _project_python() -> str:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    expected_python = project.get("requires-python")
    if not isinstance(expected_python, str) or expected_python != ">=3.12,<3.13":
        raise ReleaseError("unexpected Requires-Python policy")
    return expected_python


def _project_version() -> str:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    version = project["version"]
    dependencies = project["dependencies"]
    if not isinstance(version, str) or not isinstance(dependencies, list):
        raise ReleaseError("pyproject project version and dependencies must be declared")
    _project_python()
    if version != RELEASE_VERSION or dependencies:
        raise ReleaseError("project runtime dependencies and Requires-Python do not match the release contract")
    return version


def _version_from_source(source: bytes, *, label: str) -> str:
    tree = ast.parse(source.decode("utf-8"), filename=label)
    for statement in tree.body:
        if isinstance(statement, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "__version__" for target in statement.targets):
            value = ast.literal_eval(statement.value)
            if isinstance(value, str):
                return value
    raise ReleaseError(f"{label} does not define a string __version__")


def _version() -> str:
    project_version = _project_version()
    runtime_version = _version_from_source((SOURCE_ROOT / "__init__.py").read_bytes(), label="source __init__.py")
    if project_version != RELEASE_VERSION or runtime_version != RELEASE_VERSION:
        raise ReleaseError(f"project and runtime versions must both be {RELEASE_VERSION}")
    return RELEASE_VERSION


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _forbidden(parts: tuple[str, ...]) -> bool:
    forbidden = {
        ".agents",
        ".codex",
        ".git",
        ".gz-skills",
        ".gzlite",
        ".skills-first",
        ".superpowers",
        "AGENTS.skills-first.md",
        "AGENTS-gzlite.MD",
        "__pycache__",
        ".ruff_cache",
        ".pytest_cache",
        ".import_linter_cache",
    }
    return bool(forbidden.intersection(parts)) or ("docs" in parts and "superpowers" in parts) or "official" in "/".join(parts).lower()


def _safe_member_path(name: str, *, label: str) -> PurePosixPath:
    if not name or "\\" in name or name.startswith("/"):
        raise ReleaseError(f"{label} has an unsafe archive path: {name!r}")
    path = PurePosixPath(name)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts) or path.as_posix() != name:
        raise ReleaseError(f"{label} has an unsafe archive path: {name!r}")
    if _forbidden(path.parts):
        raise ReleaseError(f"{label} contains forbidden member: {name}")
    return path


def _validated_zip_names(archive: zipfile.ZipFile) -> tuple[tuple[str, ...], tuple[str, ...]]:
    files: list[str] = []
    directories: list[str] = []
    seen: set[str] = set()
    for info in archive.infolist():
        if stat.S_ISLNK(info.external_attr >> 16):
            raise ReleaseError(f"wheel contains an unsafe link member: {info.filename}")
        if info.is_dir() and (not info.filename.endswith("/") or info.filename.endswith("//")):
            raise ReleaseError(f"wheel has an unsafe archive path: {info.filename!r}")
        name = _safe_member_path(info.filename[:-1] if info.is_dir() else info.filename, label="wheel")
        canonical = name.as_posix()
        if canonical in seen:
            raise ReleaseError(f"wheel contains duplicate member: {canonical}")
        seen.add(canonical)
        (directories if info.is_dir() else files).append(canonical)
    return tuple(files), tuple(directories)


def _validated_tar_members(archive: tarfile.TarFile, root: str) -> tuple[tuple[tarfile.TarInfo, ...], tuple[str, ...]]:
    files: list[tarfile.TarInfo] = []
    directories: list[str] = []
    seen: set[str] = set()
    root_count = 0
    for member in archive.getmembers():
        if member.name == root:
            if not member.isdir():
                raise ReleaseError("sdist root member must be a directory")
            root_count += 1
            continue
        path = _safe_member_path(member.name, label="sdist")
        if not (member.isfile() or member.isdir()):
            raise ReleaseError(f"sdist contains an unsafe link or member type: {member.name}")
        parts = path.parts
        if not parts or parts[0] != root:
            raise ReleaseError(f"sdist member escapes the source root: {member.name}")
        canonical = path.as_posix()
        if canonical in seen:
            raise ReleaseError(f"sdist contains duplicate member: {canonical}")
        seen.add(canonical)
        if member.isfile():
            files.append(member)
        else:
            directories.append(canonical)
    if root_count != 1:
        raise ReleaseError(f"sdist must contain exactly one root directory, found {root_count}")
    return tuple(files), tuple(directories)


_CORPUS_PACKAGE = "xplane_fdau/conformance/v1"
_CORPUS_MIRRORS = ("tests/fixtures/contracts/v1", "docs/contracts/conformance/v1")
_MANIFEST_DIGEST = "70e7bb86d76b1c9ad28412b8bf5447bba09e888aee7345d71a7bd2c23e21cc03"


def _resource_tree(folder: Path) -> dict[str, bytes]:
    resources: dict[str, bytes] = {}
    if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
        raise ReleaseError(f"invalid corpus tree: {folder}")
    for resource in folder.rglob("*"):
        if resource.is_symlink() or resource.is_junction():
            raise ReleaseError(f"linked corpus member: {resource}")
        if resource.is_dir():
            continue
        if not resource.is_file():
            raise ReleaseError(f"unexpected corpus member: {resource}")
        resources[resource.relative_to(folder).as_posix()] = resource.read_bytes()
    return resources


def _corpus_mirrors(root: Path = ROOT) -> dict[str, bytes]:
    source = _resource_tree(root / "src" / _CORPUS_PACKAGE)
    manifest = source.get("manifest.json", b"")
    if hashlib.sha256(manifest).hexdigest() != _MANIFEST_DIGEST:
        raise ReleaseError("unexpected v1 conformance manifest bytes")
    inventory = {"manifest.json"}
    for entry in json.loads(manifest)["cases"]:
        inventory.add(entry["input_resource"])
        if "canonical_resource" in entry:
            inventory.add(entry["canonical_resource"])
    if source.keys() != inventory:
        raise ReleaseError("conformance corpus members differ from pinned inventory")
    mirrors = {}
    for mirror in _CORPUS_MIRRORS:
        if _resource_tree(root / mirror) != source:
            raise ReleaseError(f"corpus mirror members differ from packaged bytes: {mirror}")
        mirrors.update({f"{mirror}/{path}": payload for path, payload in source.items()})
    return mirrors


def _expected_package_files() -> dict[str, bytes]:
    expected: dict[str, bytes] = {}
    for source in SOURCE_ROOT.rglob("*"):
        if source.is_file() and (source.suffix in {".py", ".json"} or source.name == "py.typed"):
            expected[source.relative_to(SOURCE_ROOT.parent).as_posix()] = source.read_bytes()
    return expected


def _expected_directories(files: set[str]) -> set[str]:
    directories: set[str] = set()
    for name in files:
        parts = PurePosixPath(name).parts[:-1]
        for end in range(1, len(parts) + 1):
            directories.add(PurePosixPath(*parts[:end]).as_posix())
    return directories


def sdist_mirror_paths() -> tuple[set[str], set[str]]:
    """Return the approved conformance mirror files and their parent directories."""
    files = set(_corpus_mirrors())
    return files, _expected_directories(files)


def _check_metadata(payload: bytes, version: str, *, label: str) -> None:
    message = BytesParser().parsebytes(payload)
    if message.defects:
        raise ReleaseError(f"{label} metadata is malformed: {message.defects[0]}")
    expected_python = _project_python()
    for field, expected in (("Name", PROJECT), ("Version", version), ("Requires-Python", expected_python)):
        actual = message.get_all(field, [])
        if field == "Requires-Python" and len(actual) == 1:
            actual = [",".join(part.strip() for part in actual[0].split(","))]
        if actual != [expected]:
            raise ReleaseError(f"{label} metadata must contain exactly {field}: {expected}")
    if message.get_all("Requires-Dist", []):
        raise ReleaseError(f"{label} metadata declares a Requires-Dist runtime dependency")


def _check_sdist_pyproject(payload: bytes) -> None:
    try:
        archived = tomllib.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise ReleaseError(f"sdist pyproject.toml is malformed: {error}") from error
    tracked = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    if archived != tracked:
        raise ReleaseError("sdist pyproject.toml must match the tracked project configuration")


def _check_wheel_metadata(payload: bytes) -> None:
    message = BytesParser().parsebytes(payload)
    if message.defects:
        raise ReleaseError(f"wheel WHEEL metadata is malformed: {message.defects[0]}")
    expected = (
        ("Wheel-Version", "1.0"),
        ("Root-Is-Purelib", "true"),
        ("Tag", "py3-none-any"),
    )
    for field, value in expected:
        if message.get_all(field, []) != [value]:
            raise ReleaseError(f"wheel WHEEL metadata must contain exactly {field}: {value}")


def _check_wheel_record(
    payload: bytes,
    names: set[str],
    read: Callable[[str], bytes],
    *,
    record_name: str,
) -> None:
    try:
        text = payload.decode("utf-8")
        rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except (UnicodeDecodeError, csv.Error) as error:
        raise ReleaseError(f"wheel RECORD is malformed: {error}") from error

    entries: dict[str, tuple[str, str]] = {}
    for line, row in enumerate(rows, start=1):
        if len(row) != 3:
            raise ReleaseError(f"wheel RECORD row {line} must contain exactly three columns")
        name, digest, size = row
        canonical = _safe_member_path(name, label="wheel RECORD").as_posix()
        if canonical in entries:
            raise ReleaseError(f"wheel RECORD contains duplicate row: {canonical}")
        entries[canonical] = (digest, size)

    if set(entries) != names:
        missing = sorted(names - set(entries))
        extra = sorted(set(entries) - names)
        raise ReleaseError(f"wheel RECORD rows differ from file members; missing={missing}, extra={extra}")

    for name, (digest, size) in entries.items():
        if name == record_name:
            if digest or size:
                raise ReleaseError("wheel RECORD self-row must have empty digest and size")
            continue
        data = read(name)
        expected_digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode("ascii")
        if re.fullmatch(r"sha256=[A-Za-z0-9_-]{43}", digest) is None or digest != f"sha256={expected_digest}":
            raise ReleaseError(f"wheel RECORD digest is invalid for {name}")
        if size != str(len(data)):
            raise ReleaseError(f"wheel RECORD size is invalid for {name}")


def _check_package_payloads(read: Callable[[str], bytes], names: set[str], version: str, *, label: str, prefix: str = "") -> None:
    expected = _expected_package_files()
    package_names = {name for name in names if name.startswith(f"{prefix}{PACKAGE}/")}
    if package_names != {f"{prefix}{name}" for name in expected}:
        raise ReleaseError(f"{label} package members differ from the expected runtime module/resource set")
    for name, payload in expected.items():
        if read(f"{prefix}{name}") != payload:
            raise ReleaseError(f"{label} member bytes differ from tracked source: {name}")
    if _version_from_source(read(f"{prefix}{PACKAGE}/__init__.py"), label=f"{label} __init__.py") != version:
        raise ReleaseError(f"{label} runtime __version__ differs from the release version")


def _check_wheel(wheel: Path, version: str) -> None:
    expected_name = f"{PACKAGE}-{version}-py3-none-any.whl"
    if wheel.name != expected_name:
        raise ReleaseError(f"wheel must be named {expected_name}")
    dist_info = f"{PACKAGE}-{version}.dist-info"
    with zipfile.ZipFile(wheel) as archive:
        names, directories = _validated_zip_names(archive)
        if any(PurePosixPath(name).parts[0] not in {PACKAGE, dist_info} for name in names):
            raise ReleaseError("wheel member is outside the package or dist-info roots")
        licenses = [name for name in names if PurePosixPath(name).name == "LICENSE"]
        if licenses != [f"{dist_info}/licenses/LICENSE"]:
            raise ReleaseError("wheel must contain exactly one LICENSE at its expected location")
        expected_names = set(_expected_package_files()) | {
            f"{dist_info}/METADATA",
            f"{dist_info}/WHEEL",
            f"{dist_info}/entry_points.txt",
            f"{dist_info}/RECORD",
            f"{dist_info}/licenses/LICENSE",
        }
        if set(names) != expected_names or set(directories) != _expected_directories(expected_names):
            raise ReleaseError("wheel members differ from the exact expected artifact set")
        record_name = f"{dist_info}/RECORD"
        _check_wheel_record(archive.read(record_name), set(names), archive.read, record_name=record_name)
        _check_metadata(archive.read(f"{dist_info}/METADATA"), version, label="wheel")
        _check_wheel_metadata(archive.read(f"{dist_info}/WHEEL"))
        expected_entry_points = b"[console_scripts]\nxplane-fdau = xplane_fdau.cli:main\n\n"
        if archive.read(f"{dist_info}/entry_points.txt") != expected_entry_points:
            raise ReleaseError("wheel entry_points.txt differs from the expected console script")
        if archive.read(f"{dist_info}/licenses/LICENSE") != (ROOT / "LICENSE").read_bytes():
            raise ReleaseError("wheel LICENSE must match the tracked license at its expected location")
        _check_package_payloads(archive.read, set(names), version, label="wheel")


def _check_sdist(sdist: Path, version: str) -> None:
    expected_name = f"{PACKAGE}-{version}.tar.gz"
    if sdist.name != expected_name:
        raise ReleaseError(f"sdist must be named {expected_name}")
    root = f"{PACKAGE}-{version}"
    with tarfile.open(sdist, "r:gz") as archive:
        members, directories = _validated_tar_members(archive, root)
        names = {member.name for member in members}
        relative = {name.removeprefix(f"{root}/") for name in names}
        relative_directories = {name.removeprefix(f"{root}/") for name in directories}
        expected_relative = {f"src/{name}" for name in _expected_package_files()} | {
            "PKG-INFO",
            "pyproject.toml",
            "pyproject.toml.orig",
            "LICENSE",
            "README.md",
        }
        mirrors = _corpus_mirrors()
        expected_relative.update(mirrors)
        if relative != expected_relative or relative_directories != _expected_directories(expected_relative):
            raise ReleaseError("sdist members differ from the exact expected artifact set")

        def read(relative_name: str) -> bytes:
            stream = archive.extractfile(f"{root}/{relative_name}")
            if stream is None:
                raise ReleaseError(f"sdist cannot read required member: {relative_name}")
            return stream.read()

        for name, data in mirrors.items():
            if read(name) != data:
                raise ReleaseError(f"sdist member bytes differ from published corpus: {name}")
        _check_metadata(read("PKG-INFO"), version, label="sdist")
        _check_sdist_pyproject(read("pyproject.toml"))
        if read("pyproject.toml.orig") != (ROOT / "pyproject.toml").read_bytes():
            raise ReleaseError("sdist pyproject.toml.orig must match the tracked project configuration bytes")
        if read("README.md") != (ROOT / "README.md").read_bytes():
            raise ReleaseError("sdist README.md must match the tracked project documentation bytes")
        if read("LICENSE") != (ROOT / "LICENSE").read_bytes() or [name for name in relative if PurePosixPath(name).name == "LICENSE"] != ["LICENSE"]:
            raise ReleaseError("sdist must contain one tracked LICENSE at its expected location")
        _check_package_payloads(read, relative, version, label="sdist", prefix="src/")


def check_dist(directory: Path) -> ReleaseArtifacts:
    """Validate the exact wheel/sdist pair in *directory* and return hashes."""
    version = _version()
    if not directory.is_dir():
        raise ReleaseError(f"distribution directory does not exist: {directory}")
    expected = {f"{PACKAGE}-{version}-py3-none-any.whl", f"{PACKAGE}-{version}.tar.gz"}
    entries = tuple(directory.iterdir())
    if any(path.name == ".gitignore" and not path.is_file() for path in entries):
        raise ReleaseError("dist .gitignore marker must be a file")
    actual = {path.name for path in entries if path.name != ".gitignore"}
    if actual != expected:
        raise ReleaseError(f"dist must contain exactly {sorted(expected)}, found {sorted(actual)}")
    wheel = directory / f"{PACKAGE}-{version}-py3-none-any.whl"
    sdist = directory / f"{PACKAGE}-{version}.tar.gz"
    _check_wheel(wheel, version)
    _check_sdist(sdist, version)
    return ReleaseArtifacts(wheel, sdist, _sha256(wheel), _sha256(sdist))


def main(argv: list[str] | None = None) -> int:
    """Run a non-publishing release validation command."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    dist = commands.add_parser("check-dist", help="validate the local wheel and sdist")
    dist.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        artifacts = check_dist(args.directory)
        print(json.dumps(artifacts.__dict__, default=str, sort_keys=True))
    except ReleaseError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
