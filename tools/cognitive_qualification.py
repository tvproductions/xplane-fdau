"""Qualify installed cognitive engines with GZ Lite controls. See fixtures/NOTICE."""

import hashlib
import json
import platform
import sys
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, Protocol

FIXTURES = Path(__file__).with_name("fixtures") / "cognitive-v1.json"
FIXTURES_SHA256 = "466c2d0836231335f0f9abe09cd6c73b509db113ae556952b62cf4a8fee00eee"


class Score(Protocol):
    """A located score supplied by the candidate engine."""

    @property
    def name(self) -> str: ...

    @property
    def line(self) -> int: ...

    @property
    def score(self) -> int: ...


type Engine = Callable[[str, str], Iterable[Score]]


def score_rows(scores: Iterable[Score]) -> list[dict[str, Any]]:
    """Reject coerced numbers, including booleans that compare equal to 0 or 1."""
    rows = []
    for row in scores:
        name, line, score = row.name, row.line, row.score
        if type(name) is not str or not name or type(line) is not int or line < 1 or type(score) is not int or score < 0:
            raise ValueError("Invalid cognitive name, line or score")
        rows.append({"name": name, "line": line, "score": score})
    return rows


def _observe(engine: Engine, case: dict[str, Any]) -> dict[str, Any]:
    name = case["name"]
    expected = case.get("scores", case.get("error"))
    if name == "template_interpolation":
        expected = "SyntaxError"
    try:
        observed = score_rows(engine(case["source"], f"<qualification:{name}>"))
    except SyntaxError:
        observed = "SyntaxError"
    except (Exception, SystemExit) as error:
        # A candidate that exits successfully still failed to supply a score.
        observed = {"error": type(error).__name__, "message": str(error)}
    return {"case": name, "expected": expected, "observed": observed, "passed": expected == observed}


def qualify(engine: Engine) -> dict[str, Any]:
    """Apply the sole grammar adjustment to the complete GZ Lite 0.31.1 population."""
    if sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 12):
        raise ValueError("Cognitive qualification requires CPython 3.12")
    payload = FIXTURES.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != FIXTURES_SHA256:
        raise ValueError("Cognitive fixtures differ from GZ Lite 0.31.1")
    fixtures = json.loads(payload)
    cases = [_observe(engine, case) for case in fixtures["cases"]]
    return {
        "contract": fixtures["contract"],
        "fixtures_sha256": digest,
        "fixtures_runtime": fixtures["runtime"],
        "runtime": "CPython 3.12",
        "python": platform.python_version(),
        "adaptation": {"case": "template_interpolation", "expected": "SyntaxError", "gz_lite_review": "pending"},
        "status": "passed" if all(case["passed"] for case in cases) else "failed",
        "cases": cases,
    }
