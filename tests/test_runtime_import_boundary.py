"""Adversarial tests for the complete runtime import boundary."""

from __future__ import annotations

import ast
import unittest
from collections import deque
from importlib.util import resolve_name
from pathlib import Path

from tools.runtime_imports import runtime_import_violations

ROOT = Path(__file__).resolve().parents[1]


_ROOT_PACKAGE = "xplane_fdau"
_ALLOWED = {
    "__init__": set(),
    "contracts": set(),
    "measurements": {"contracts"},
    "bindings": {"contracts", "measurements"},
    "acquisition": {"contracts", "measurements", "bindings"},
    "canonical": {"contracts", "measurements", "bindings", "acquisition"},
}
_ADAPTERS = {"formats", "sinks", "cli"}


def _targets(node: ast.Import | ast.ImportFrom, package: str) -> list[str]:
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    base = resolve_name("." * node.level + (node.module or ""), package)
    return [base, *(f"{base}.{alias.name}" for alias in node.names)]


# The binding validators and readers already share these measurement helpers.
# Keep the exception limited to the names used by the C4.2 baseline.
_BINDING_IMPORTS = {
    "measurements.models": {"ApplicabilitySelector", "MeasurementCatalog", "MeasurementDefinition"},
    "measurements._definition_io": {"_domain_tree", "_duplicates", "_plain"},
    "measurements._definition_validation": {"_definition_collection", "_fields", "_null", "_required", "_text_field", "_validate_authority_fields"},
}


def _binding_violations(node: ast.Import | ast.ImportFrom, package: str, module: str) -> list[str]:
    allowed: set[str] = set()
    targets = _targets(node, package)
    if isinstance(node, ast.ImportFrom):
        base = targets.pop(0).removeprefix(_ROOT_PACKAGE + ".")
        allowed = {f"{base}.{name}" for name in _BINDING_IMPORTS.get(base, set())}
    names = (name.removeprefix(_ROOT_PACKAGE + ".") for name in targets if name.startswith(_ROOT_PACKAGE + "."))
    return [f"{module} -> {name}" for name in names if (name == "measurements" or name.startswith("measurements.")) and name not in allowed]


def _local_targets(node: ast.Import | ast.ImportFrom, package: str, indexed: set[str]) -> set[str]:
    result = set()
    for name in _targets(node, package):
        if not name.startswith(_ROOT_PACKAGE + "."):
            continue
        parts = name.split(".")[1:]
        for depth in range(1, len(parts) + 1):
            candidate = ".".join(parts[:depth])
            if candidate in indexed:
                result.add(candidate)
    return result


def _dependency_paths(sources: dict[str, str]) -> list[str]:
    """Follow package imports, including implicit initializer and re-export edges."""
    modules = {path.removesuffix(".py").replace("/", ".").removesuffix(".__init__"): path for path in sources}
    indexed = set(modules) | _ADAPTERS | set(_ALLOWED)
    edges: dict[str, set[str]] = {module: set() for module in modules}
    violations: list[str] = []
    for module, path in modules.items():
        components = module.split(".")
        names = components if path.endswith("__init__.py") else components[:-1]
        package = ".".join([_ROOT_PACKAGE, *names]) if module != "__init__" else _ROOT_PACKAGE
        for length in range(1, len(components)):
            edges[module].add(".".join(components[:length]))
        for node in ast.walk(ast.parse(sources[path], filename=path)):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                edges[module].update(_local_targets(node, package, indexed))
                if components[0] == "bindings":
                    violations.extend(_binding_violations(node, package, module))
    return violations + [path for origin in sorted(modules) for path in _violations_from(origin, edges)]


def _violations_from(origin: str, edges: dict[str, set[str]]) -> list[str]:
    layer = origin.split(".")[0]
    if layer not in _ALLOWED:
        return []
    forbidden = _ADAPTERS | (_ALLOWED.keys() - _ALLOWED[layer] - {layer, "__init__"})
    violations: list[str] = []
    seen = {origin}
    pending = deque([(origin, origin)])
    while pending:
        current, route = pending.popleft()
        for target in sorted(edges.get(current, set())):
            if target in seen:
                continue
            seen.add(target)
            path = f"{route} -> {target}"
            if target.split(".")[0] in forbidden:
                violations.append(path)
            else:
                pending.append((target, path))
    return violations


class RuntimeImportBoundaryTests(unittest.TestCase):
    """Keep every shipped module package-local, synchronous, and host-neutral."""

    def test_every_runtime_module_uses_only_approved_static_imports(self) -> None:
        """Adding any unapproved edge anywhere in the wheel must fail."""
        violations: list[str] = []
        runtime_paths = tuple(sorted((ROOT / "src/xplane_fdau").rglob("*.py")))
        self.assertTrue(runtime_paths)
        for path in runtime_paths:
            violations.extend(
                runtime_import_violations(
                    path.read_text(encoding="utf-8"),
                    filename=str(path.relative_to(ROOT)),
                )
            )

        self.assertEqual([], violations)

    def test_guard_accepts_stdlib_package_local_and_relative_imports(self) -> None:
        """The guard must not reject the supported runtime dependency directions."""
        source = """
from __future__ import annotations
import importlib.resources
from importlib import resources
from pathlib import Path
import xplane_fdau.formats.xplane_fdr
from . import models
from ..formats import xplane_fdr

resources.files("xplane_fdau")
importlib.resources.files("xplane_fdau")
"""

        self.assertEqual((), runtime_import_violations(source))

    def test_guard_rejects_providers_network_clients_and_third_party_imports(self) -> None:
        """Every forbidden static root must be diagnosed independently."""
        for module in (
            "xplane_fdr",
            "xpwebapi",
            "XPPython3",
            "xp",
            "XPLM",
            "q4xpcc",
            "socket",
            "http.client",
            "urllib.request",
            "requests",
        ):
            with self.subTest(module=module):
                violations = runtime_import_violations(f"import {module}\n")
                self.assertEqual(1, len(violations))
                self.assertIn(module.split(".", 1)[0], violations[0])

    def test_guard_rejects_direct_aliased_and_indirect_dynamic_imports(self) -> None:
        """Renaming or copying a loader must not bypass the runtime boundary."""
        cases = {
            "builtin": '__import__("requests")',
            "builtins attribute": 'import builtins\nbuiltins.__import__("requests")',
            "importlib builtin alias": 'from importlib import __import__ as load\nload("requests")',
            "importlib builtin attribute": 'import importlib\nimportlib.__import__("requests")',
            "module alias": 'import importlib as loader\nloader.import_module("requests")',
            "symbol alias": 'from importlib import import_module as load\nload("requests")',
            "assigned alias": 'import importlib\nload = importlib.import_module\nload("requests")',
            "importlib dict direct": 'import importlib\nimportlib.__dict__["import_module"]("requests")',
            "importlib dict assigned": ('import importlib\nload = importlib.__dict__["import_module"]\nload("requests")'),
            "importlib dict module alias": ('import importlib as loader\nload = loader.__dict__["import_module"]\nload("requests")'),
            "builtins vars direct": 'import builtins\nvars(builtins)["__import__"]("requests")',
            "builtins vars assigned": ('import builtins\nload = vars(builtins)["__import__"]\nload("requests")'),
            "builtins vars module alias": ('import builtins as core\nload = vars(core)["__import__"]\nload("requests")'),
            "builtins vars symbol alias": (
                'from builtins import vars as namespace\nimport builtins\nload = namespace(builtins)["__import__"]\nload("requests")'
            ),
            "importlib getattr direct": 'import importlib\ngetattr(importlib, "import_module")("requests")',
            "importlib getattr assigned": ('import importlib\nload = getattr(importlib, "import_module")\nload("requests")'),
            "builtins getattr direct": 'import builtins\ngetattr(builtins, "__import__")("requests")',
            "builtins getattr assigned": ('import builtins\nload = getattr(builtins, "__import__")\nload("requests")'),
            "builtins getattr symbol alias": (
                'from builtins import getattr as lookup\nimport importlib\nload = lookup(importlib, "import_module")\nload("requests")'
            ),
            "module spec": "from importlib.util import module_from_spec as build\nbuild(spec)",
            "run module": 'import runpy\nrunpy.run_module("payload")',
            "resolve name": 'import pkgutil\npkgutil.resolve_name("payload:entry")',
        }

        for name, source in cases.items():
            with self.subTest(name=name):
                violations = runtime_import_violations(source)
                self.assertTrue(violations)
                self.assertIn("dynamic import", violations[0])

    def test_binding_measurement_imports(self) -> None:
        """Only existing measurement references and shared wire helpers may cross this edge."""
        self.assertEqual([], _dependency_paths({"bindings/models.py": "from ..measurements.models import ApplicabilitySelector"}))
        for statement in (
            "from ..measurements._definition_io import _other as hidden",
            "from ..measurements import dumps_measurement_catalog_v1",
            "import xplane_fdau.measurements.other",
        ):
            with self.subTest(statement=statement):
                self.assertTrue(_dependency_paths({"bindings/models.py": statement}))

    def test_domain_dependency_directions(self) -> None:
        """Follow the dependency direction through every shipped package."""
        root = ROOT / "src/xplane_fdau"
        sources = {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8") for path in root.rglob("*.py")}
        for package in ("contracts", "measurements", "bindings", "acquisition"):
            with self.subTest(package=package):
                self.assertTrue(any(path.startswith(package + "/") and not path.endswith("__init__.py") for path in sources))
        self.assertIn("canonical.py", sources)
        self.assertEqual([], _dependency_paths(sources))

    def test_domain_guard_detects_absolute_and_relative_edges(self) -> None:
        for package, source in (
            ("contracts", "import xplane_fdau.bindings.models"),
            ("contracts", "from ..measurements import models"),
            ("contracts", "from .. import bindings"),
            ("bindings", "from .. import acquisition"),
            ("bindings", "from xplane_fdau.formats import xplane_fdr"),
            ("bindings", "import xplane_fdau.sinks"),
            ("bindings", "from ..cli import main"),
            ("acquisition", "from ..formats import xplane_fdr"),
            ("acquisition", "from .. import sinks"),
            ("acquisition", "import xplane_fdau.cli"),
        ):
            with self.subTest(package=package, source=source):
                self.assertTrue(_dependency_paths({f"{package}/models.py": source}))
        self.assertEqual([], _dependency_paths({"bindings/models.py": "from ..contracts import values"}))

    def test_transitive_model_edges(self) -> None:
        """An inward origin must identify the whole route even through a cycle."""
        sources = {
            "measurements/models.py": "from ..acquisition import models as later",
            "acquisition/models.py": "from .. import bindings",
            "bindings/__init__.py": "from ..contracts.identity import DefinitionRef",
            "contracts/identity.py": "from . import _hop",
            "contracts/_hop.py": "from . import identity\nfrom ..measurements import models",
        }
        self.assertTrue(_dependency_paths(sources))
        self.assertIn("measurements.models -> acquisition.models", _dependency_paths(sources))
        self.assertIn("contracts.identity -> contracts._hop -> measurements.models", _dependency_paths(sources))
        for adapter in ("formats", "sinks", "cli"):
            with self.subTest(adapter=adapter):
                graph = {
                    "canonical.py": "from .bridge import alias",
                    "bridge/__init__.py": f"from xplane_fdau.{adapter} import value as alias",
                    f"{adapter}.py": "",
                }
                self.assertIn(f"canonical -> bridge -> {adapter}", _dependency_paths(graph))

    def test_canonical_is_outermost(self) -> None:
        """Importing the dispatcher is optional for its dependencies."""
        core = {
            "contracts/__init__.py": "",
            "measurements/models.py": "from ..contracts import DefinitionRef",
            "bindings/models.py": "from ..measurements.models import ApplicabilitySelector",
            "acquisition/models.py": "from ..bindings import models",
            "canonical.py": "import xplane_fdau.acquisition.models as data",
            "loop.py": "from . import loop",
        }
        self.assertEqual([], _dependency_paths(core))
        for start in ("contracts", "measurements", "bindings", "acquisition"):
            with self.subTest(start=start):
                paths = _dependency_paths(
                    {
                        **core,
                        f"{start}/__init__.py": "from ._shim import encode",
                        f"{start}/_shim.py": "def go():\n    from ..canonical import canonical_bytes as encode",
                    }
                )
                self.assertIn(f"{start} -> {start}._shim -> canonical", paths)
        self.assertIn("__init__ -> canonical", _dependency_paths({**core, "__init__.py": "from . import canonical"}))


if __name__ == "__main__":
    unittest.main()
