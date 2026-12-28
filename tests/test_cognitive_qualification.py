"""Check the independent GZ Lite controls on the project's CPython grammar."""

import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from gz_mindload import score_cognitive

from tools import cognitive_qualification as qualification


class QualificationTests(unittest.TestCase):
    def test_installed_engine_qualifies_against_the_pinned_population(self) -> None:
        report = qualification.qualify(score_cognitive)
        json.dumps(report)
        self.assertEqual("passed", report["status"])
        self.assertEqual("466c2d0836231335f0f9abe09cd6c73b509db113ae556952b62cf4a8fee00eee", report["fixtures_sha256"])
        self.assertEqual("CPython 3.12", report["runtime"])
        self.assertEqual("pending", report["adaptation"]["gz_lite_review"])
        cases = {case["case"]: case for case in report["cases"]}
        self.assertEqual(42, len(cases))
        for name in ("template_interpolation", "syntax_error", "invalid_module_break", "invalid_module_return"):
            self.assertEqual("SyntaxError", cases[name]["observed"])
        for score in (15, 16):
            self.assertEqual([{"name": "boundary", "line": 1, "score": score}], cases[f"ceiling_{score}"]["observed"])
        self.assertEqual([2, 4], [row["line"] for row in cases["guarded_duplicate_names"]["observed"]])

    def test_incorrect_discovery_and_non_native_numbers_cannot_match(self) -> None:
        for rows in (
            [],
            [SimpleNamespace(name="plain", line=True, score=0)],
            [SimpleNamespace(name="plain", line=1, score=False)],
            [SimpleNamespace(name="plain", line=1, score=0.0)],
            [SimpleNamespace(name="plain", line=1, score=1)],
            [SimpleNamespace(name="wrong", line=1, score=0)],
            [SimpleNamespace(name="plain", line=2, score=0)],
            [SimpleNamespace(name="plain", line=1, score=0)] * 2,
        ):
            with self.subTest(rows=rows):
                report = qualification.qualify(lambda source, filename, answer=rows: answer)
                self.assertEqual("failed", report["status"])
                self.assertFalse(report["cases"][0]["passed"])
                json.dumps(report)

    def test_engine_exit_and_malformed_results_preserve_other_observations(self) -> None:
        def candidate(source: str, filename: str):
            if source.startswith("def plain"):
                raise SystemExit(0)
            if source.startswith("def render"):
                return [object()]
            return score_cognitive(source, filename)

        report = qualification.qualify(candidate)
        self.assertEqual("failed", report["status"])
        self.assertEqual("SystemExit", report["cases"][0]["observed"]["error"])
        self.assertEqual(["plain", "template_interpolation"], [case["case"] for case in report["cases"] if not case["passed"]])
        json.dumps(report)

    def test_truncated_fixture_cannot_qualify(self) -> None:
        truncated = b'{"contract":"gzkit-cognitive-v1","cases":[{"name":"plain","source":"pass","scores":[]}]}'
        with patch.object(Path, "read_bytes", return_value=truncated), self.assertRaises(ValueError):
            qualification.qualify(score_cognitive)
