"""Run the locked secrets hook over complete, Windows-safe tracked-file batches."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

type Runner = Callable[..., subprocess.CompletedProcess[bytes]]
_COMMAND_LIMIT = 24_000


def _units(command: Sequence[str]) -> int:
    """Measure CreateProcess quoting in UTF-16 code units, including the NUL."""
    return len(subprocess.list2cmdline(command).encode("utf-16-le")) // 2 + 1


def batches(prefix: tuple[str, ...], paths: Sequence[str]) -> Iterator[tuple[str, ...]]:
    """Yield paths in Git order. An empty batch denotes one unlaunchable argument."""
    base = _units(prefix)
    size = base
    batch: list[str] = []
    for path in paths:
        cost = _units((path,))  # One separator in place of the single-argument terminator.
        if batch and size + cost > _COMMAND_LIMIT:
            yield tuple(batch)
            batch = []
            size = base
        if base + cost > _COMMAND_LIMIT:
            print(f"Tracked path exceeds the command limit: {path!r}", file=sys.stderr)
            yield ()
            continue
        batch.append(path)
        size += cost
    if batch:
        yield tuple(batch)


def _tracked_paths(scope: Sequence[str], runner: Runner) -> list[str]:
    """Read unquoted Git names without newline conversion."""
    result = runner(("git", "ls-files", "-z", "--", *scope), check=False, capture_output=True)
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, result.args)
    paths = result.stdout.decode("utf-8", errors="strict").split("\0")
    if paths.pop() or not paths or "" in paths:
        raise ValueError("empty or incomplete tracked-file inventory")
    return paths


def _readable(path: str) -> bool:
    """The hook's invalid-file filter silently ignores missing input."""
    try:
        with Path(path).open("rb") as stream:
            stream.read(1)
    except OSError:
        print(f"Incomplete secrets scan: cannot read {path!r}", file=sys.stderr)
        return False
    return True


def _baseline(path: Path, runner: Runner) -> bytes:
    """Apply the original unstaged guard before substituting any private copies."""
    if runner(("git", "diff", "--quiet", "--", str(path)), check=False).returncode:
        raise ValueError("check for unstaged baseline changes failed")
    data = path.read_bytes()
    settings = json.loads(data)
    if not isinstance(settings, dict) or not isinstance(settings.get("filters_used"), list):
        raise ValueError("invalid baseline settings")
    for rule in settings["filters_used"]:
        if not isinstance(rule, dict) or not isinstance(rule.get("path"), str):
            raise ValueError("invalid baseline filter")
        if rule["path"].endswith(".should_exclude_file"):
            raise ValueError("existing file filters conflict with the baseline self-filter")
    return data


def _detector(value: object) -> str:
    """Only use type labels supplied by the locked detector inventory."""
    from detect_secrets.core.plugins.util import get_mapping_from_secret_type_to_class

    if not isinstance(value, str) or value not in get_mapping_from_secret_type_to_class():
        raise ValueError("unknown detector")
    return value


def _audit_coordinates(row: object, reviewed: set[str]) -> Iterator[str]:
    """The CLI includes literal candidates and source lines. Keep coordinates only."""
    if not isinstance(row, dict) or not isinstance(row.get("filename"), str):
        raise ValueError("missing audit source")
    if row["filename"].replace("\\", "/") not in reviewed:
        raise ValueError("unexpected audit source")
    name = row["filename"]
    category = row.get("category")
    if category not in ("VERIFIED_FALSE", "VERIFIED_TRUE", "UNVERIFIED"):
        raise ValueError("invalid assessment")
    detectors, lines = row.get("types"), row.get("lines")
    if not isinstance(detectors, list) or not detectors or not isinstance(lines, dict) or not lines:
        raise ValueError("invalid report row")
    labels = ", ".join(_detector(item) for item in detectors)
    for line in lines:
        if not re.fullmatch("[1-9][0-9]*", line):
            raise ValueError("invalid report location")
        yield f"{name}:{line}: {labels} ({category})"


def run_audit(command: tuple[str, ...], runner: Runner) -> int:
    """Run the independent audit without copying raw report contents to CI logs."""
    try:
        reviewed = json.loads(Path(command[-1]).read_bytes())["results"]
        if not isinstance(reviewed, dict):
            raise ValueError("invalid audit sources")
        process = runner(command, capture_output=True, check=False, env={**os.environ, "PYTHONUTF8": "1"})
        if process.returncode or process.stderr.strip():
            raise ValueError("audit process failed")
        # The locked loader converts both Windows and POSIX separators to the local one.
        allowed = {name.replace("\\", "/") for name in reviewed}
        rows = json.loads(process.stdout)["results"]
        if not isinstance(rows, list):
            raise ValueError("malformed audit")
        locations = [location for row in rows for location in _audit_coordinates(row, allowed)]
    except (OSError, ValueError, KeyError, TypeError, ImportError) as error:
        print(f"Incomplete secrets audit: {type(error).__name__}", file=sys.stderr)
        return 2
    for location in locations:
        print(location)
    print(f"Secrets audit: {len(rows)} matched baseline entries")
    return int(any(row["category"] != "VERIFIED_FALSE" for row in rows))


def _locations(name: str, rows: object) -> Iterator[str]:
    """Validate the locked hook's JSON rows and expose only review coordinates."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("invalid findings list")
    for row in rows:
        if not isinstance(row, dict) or row.get("filename") != name:
            raise ValueError("invalid finding path")
        detector, line = row.get("type"), row.get("line_number")
        if type(line) is not int or line <= 0:
            raise ValueError("invalid detector or location")
        digest = row.get("hashed_secret")
        if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{40}", digest):
            raise ValueError("invalid finding digest")
        yield f"{name!r}:{line}: {_detector(detector)}"


def _report(output: bytes, paths: Sequence[str]) -> None:
    """Print only validated results associated with this invocation."""
    report = json.loads(output)
    results = report.get("results") if isinstance(report, dict) else None
    if not isinstance(results, dict) or not results:
        raise ValueError("missing findings")
    allowed = {os.path.normpath(path) for path in paths}
    for name, rows in results.items():
        if os.path.normpath(name) not in allowed:
            raise ValueError("unexpected finding path")
        for location in _locations(name, rows):
            print(location, file=sys.stderr)


def _hook_result(process: subprocess.CompletedProcess[bytes], paths: Sequence[str]) -> int:
    """Distinguish a detector result from parse, launch or input failures."""
    code = process.returncode
    if code == 1:
        _report(process.stdout, paths)
    elif code or process.stdout.strip():
        print(f"Incomplete secrets scan: unexpected hook result ({code})", file=sys.stderr)
        return code or 2
    if any(not re.fullmatch(rb"\[\w+\]\tINFO\t.*", line) for line in process.stderr.splitlines()):
        print("Incomplete secrets scan: unexpected scanner diagnostics", file=sys.stderr)
        return 2
    return code


def _run_batch(prefix: tuple[str, ...], batch: tuple[str, ...], copy: Path, reviewed: bytes, runner: Runner) -> int:
    """Give one hook invocation its own disposable baseline."""
    paths = tuple(path for path in batch if _readable(path))
    if not paths:
        return 2
    copy.write_bytes(reviewed)
    process = runner((*prefix, *paths), capture_output=True, check=False, env={**os.environ, "PYTHONUTF8": "1"})
    code = _hook_result(process, paths)
    if copy.read_bytes() != reviewed:
        print("Incomplete secrets scan: hook changed its private baseline", file=sys.stderr)
        return code if code not in (0, 1) else 2
    return 2 if code in (0, 1) and len(paths) != len(batch) else code


def _command(command: tuple[str, ...], copy: Path) -> tuple[str, ...]:
    """Reuse the hook's original basename policy when pointing it at an absolute copy."""
    # detect-secrets 1.5 compares basename(input) with the full --baseline argument.
    pattern = r"(?:^|[\\/])" + re.escape(Path(command[-1]).name) + r"\Z"
    return (*command[:-1], str(copy), "--exclude-files", pattern, "--json", "-v", "--")


def _scan_batches(command: tuple[str, ...], paths: Sequence[str], runner: Runner, reviewed: bytes, directory: Path) -> int:
    """Measure using an equal-width placeholder for the private filename."""
    prefix = _command(command, directory / "00000000.json")
    result = 0
    for index, batch in enumerate(batches(prefix, paths)):
        copy = directory / f"{index:08d}.json"
        try:
            code = _run_batch(_command(command, copy), batch, copy, reviewed, runner)
        except (OSError, ValueError, ImportError) as error:
            print(f"Incomplete secrets scan: batch {index + 1} ({type(error).__name__})", file=sys.stderr)
            code = 2
        if result in (0, 1):
            result = code or result
    return result


def run_scan(command: tuple[str, ...], scope: Sequence[str], runner: Runner) -> int:
    """Run every possible batch without allowing hook writes to the tracked baseline."""
    try:
        paths = _tracked_paths(scope, runner)
        original = Path(command[-1])
        reviewed = _baseline(original, runner)
        with tempfile.TemporaryDirectory() as scratch:
            result = _scan_batches(command, paths, runner, reviewed, Path(scratch))
        if original.read_bytes() != reviewed:
            raise ValueError("baseline changed during scan")
        return result
    except subprocess.CalledProcessError as error:
        print(f"Incomplete secrets scan: tracked-file enumeration failed ({error.returncode})", file=sys.stderr)
        return error.returncode if error.returncode != 1 else 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Incomplete secrets scan: check Git inventory, baseline and scratch space ({type(error).__name__})", file=sys.stderr)
        return 2
