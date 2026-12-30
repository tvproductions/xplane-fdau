"""Regression controls for the Windows tracked-file scanner."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import override
from unittest.mock import Mock, patch

from tools import quality, quality_secrets

SCAN = quality.COMMANDS["security"][1]


def units(args):
    return len(subprocess.list2cmdline(args).encode("utf-16-le")) // 2 + 1


def git_result(data, code=0):
    return subprocess.CompletedProcess(("git",), code, stdout=data, stderr=b"")


class TrackedCommandTests(unittest.TestCase):
    @patch.object(quality_secrets, "_readable", return_value=True)
    def test_realistic_windows_inventory_scans_every_path_once(self, readable):
        paths = [f"tracked file {i:04d}.txt" for i in range(1000)]
        paths += ["-option", "suite/\U0001f6e9.txt", "a\nb", 'a"b', "end slash \\"]
        paths.append("a" * (42455 - units((*SCAN.command, *paths)) - 1))
        self.assertEqual(42455, units((*SCAN.command, *paths)))
        observed = []

        def runner(command, **kwargs):
            if command[:2] == ("git", "diff"):
                return git_result(b"")
            if command[0] == "git":
                self.assertIn("-z", command)
                return git_result(("\0".join(paths) + "\0").encode())
            self.assertLessEqual(units(command), 24000)
            observed.extend(command[command.index("--") + 1 :])
            return subprocess.CompletedProcess(command, 0, b"", b"")

        self.assertEqual(0, quality.run_steps([SCAN], runner))
        self.assertEqual(paths, observed)
        self.assertEqual(len(paths), readable.call_count)

    def test_empty_failed_and_malformed_inventories_do_not_scan(self):
        for response in (git_result(b""), git_result(b"x", 7), git_result(b"\xff\0"), git_result(b"unfinished")):
            with self.subTest(response=response):
                runner = Mock(return_value=response)
                self.assertEqual(response.returncode or 2, quality.run_steps([SCAN], runner))
                runner.assert_called_once()

    def test_exact_limit_and_overflow_do_not_drop_later_paths(self):
        prefix = ("scanner", "a b", "--")
        exact = "x" * (24000 - units(prefix) - 1)
        oversized = exact[:-1] + "\U0001f6e9"
        self.assertEqual(24000, units((*prefix, exact)))
        self.assertEqual([(exact,), (), ("last",)], list(quality_secrets.batches(prefix, [exact, oversized, "last"])))

    @patch.object(quality_secrets, "_readable", return_value=True)
    def test_errors_and_findings_do_not_stop_later_batches(self, readable):
        paths = [str(i) * 13000 for i in range(4)]
        calls = []
        outcomes = iter([0, 1, OSError("launch failure"), 0])

        def runner(command, **kwargs):
            if command[0] == "git":
                return git_result(("\0".join(paths) + "\0").encode())
            calls.append(command[-1])
            code = next(outcomes)
            if isinstance(code, OSError):
                raise code
            return subprocess.CompletedProcess(command, code, finding(command[-1]) if code == 1 else b"", b"")

        self.assertEqual(2, quality.run_steps([SCAN], runner))
        self.assertEqual(paths, calls)
        self.assertEqual(len(paths), readable.call_count)


def finding(name):
    row = {"filename": name, "line_number": 4, "type": "Hex High Entropy String", "hashed_secret": "0" * 40, "unexpected": "private-value"}
    return json.dumps({"results": {name: [row]}}).encode()


class HookExecutionTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.baseline = Path(quality.SECRET_BASELINE)
        self.original = self.baseline.read_bytes()
        self.output = self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.errors = self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.private = []
        self.addCleanup(self.check_original)

    def check_original(self):
        self.assertEqual(self.original, self.baseline.read_bytes())
        for copy in self.private:
            self.assertFalse(copy.exists())
        self.assertNotIn("private-value", self.output.getvalue() + self.errors.getvalue())

    def run_hook(self, callback, paths=("tools/quality.py",)):
        def runner(command, **kwargs):
            if command[:2] == ("git", "ls-files"):
                return git_result(("\0".join(paths) + "\0").encode())
            if command[0] == "git":
                return git_result(b"")
            snapshot = Path(command[command.index("--baseline") + 1])
            self.assertNotEqual(self.baseline.resolve(), snapshot.resolve())
            self.assertEqual(self.original, snapshot.read_bytes())
            self.private.append(snapshot)
            status, report, diagnostics = callback(snapshot, command[-1])
            return subprocess.CompletedProcess(command, status, report, diagnostics)

        return quality.run_steps([SCAN], runner)

    def test_ambiguous_or_malformed_hook_outputs_block_success(self):
        for response in (
            (1, b"", b""),
            (1, b"private-value", b""),
            (1, b'{"results":{}}', b""),
            (1, finding("other.txt"), b""),
            (1, b'{"results":{"tools/quality.py":[{}]}}', b""),
            (0, b"unexpected output", b""),
            (0, b"", b"[scan]\tWARNING\tUnable to open file: private-value"),
            (0, b"", b"[scan]\tERROR\tUnable to load plugins!"),
        ):
            with self.subTest(response=response):
                self.assertEqual(2, self.run_hook(lambda *args, result=response: result))
        self.assertIn("incomplete", self.errors.getvalue().lower())

    def test_findings_survive_an_unreadable_input(self):
        def hook(snapshot, path):
            return 1, finding(path), b""

        self.assertEqual(2, self.run_hook(hook, ("missing file.py", "tools/quality.py")))
        self.assertEqual(1, len(self.private))
        self.assertIn("Hex High Entropy String", self.errors.getvalue())
        self.assertIn("missing file.py", self.errors.getvalue())
        self.assertIn("tools/quality.py", self.errors.getvalue())

    def test_changed_private_copy_cannot_affect_the_next_batch(self):
        paths = ["a" * 13000, "b" * 13000, "c" * 13000]

        def hook(snapshot, path):
            if path == paths[0]:
                snapshot.write_bytes(b"changed")
                return 0, b"", b""
            if path == paths[1]:
                raise OSError("private-value")
            return 1, finding(path), b""

        with patch.object(quality_secrets, "_readable", return_value=True):
            self.assertEqual(2, self.run_hook(hook, paths))
        self.assertEqual(3, len(self.private))
        self.assertIn("Hex High Entropy String", self.errors.getvalue())
        self.assertIn("baseline", self.errors.getvalue().lower())

    def test_conflicting_file_filter_and_cleanup_error_are_incomplete(self):
        settings = json.loads(self.original)
        settings["filters_used"].append({"path": "detect_secrets.filters.regex.should_exclude_file", "pattern": ["fixture"]})
        with patch.object(Path, "read_bytes", return_value=json.dumps(settings).encode()):
            self.assertEqual(2, self.run_hook(lambda *_: self.fail("conflicting filters reached hook")))
        with patch("tempfile.TemporaryDirectory.__exit__", side_effect=OSError("cleanup failed")):
            self.assertEqual(2, self.run_hook(lambda *_: (0, b"", b"")))

    def test_unknown_detector_or_unstructured_diagnostics_cannot_claim_success(self):
        unexpected = finding("tools/quality.py").replace(b"Hex High Entropy String", b"private-value")
        for response in (
            (0, b"", b"failed to scan private-value"),
            (1, finding("tools/quality.py"), b"private-value"),
            (1, unexpected, b""),
        ):
            with self.subTest(response=response):
                self.assertEqual(2, self.run_hook(lambda *args, result=response: result))

    def test_invalid_baseline_rule_does_not_abort_independent_steps(self):
        calls = []
        settings = json.loads(self.original)
        settings["filters_used"].append({"path": None})

        def runner(command, **kwargs):
            calls.append(command[0])
            if command[0] == "git":
                return git_result(b"tools/quality.py\0")
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with patch.object(Path, "read_bytes", return_value=json.dumps(settings).encode()):
            self.assertEqual(2, quality.quality_analysis.run_analysis([SCAN, quality.Step("next", ("next",))], runner))
        self.assertEqual(["git", "git", "next"], calls)


class AuditOutputTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.report = quality.COMMANDS["security"][2]
        self.out = self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.err = self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.synthetic = self.id().encode().hex()[:16]
        self.source_name: str = next(iter(json.loads(Path(quality.SECRET_BASELINE).read_bytes())["results"]))
        self.row = {
            "filename": self.source_name,
            "lines": {"1": "private-value"},
            "secrets": self.synthetic,
            "category": "VERIFIED_FALSE",
            "types": ["Hex High Entropy String"],
        }
        self.addCleanup(self.check_output)

    def check_output(self):
        self.assertNotIn("private-value", self.out.getvalue() + self.err.getvalue())
        self.assertNotIn(self.synthetic, self.out.getvalue() + self.err.getvalue())

    def check_both(self, code, stdout, stderr, expected):
        for run in (quality.run_steps, quality.quality_analysis.run_analysis):
            with self.subTest(run=run):
                runner = Mock(return_value=subprocess.CompletedProcess(self.report.command, code, stdout, stderr))
                self.assertEqual(expected, run([self.report], runner))
                self.assertTrue(runner.call_args.kwargs.get("capture_output"))

    def test_completed_audit_only_prints_validated_safe_metadata(self):
        self.check_both(0, json.dumps({"results": [self.row]}).encode(), b"", 0)
        self.assertIn(self.source_name, self.out.getvalue() + self.err.getvalue())
        self.assertIn("VERIFIED_FALSE", self.out.getvalue() + self.err.getvalue())

    def test_confirmed_or_unreviewed_audit_rows_remain_findings(self):
        for verdict in ("VERIFIED_TRUE", "UNVERIFIED"):
            self.check_both(0, json.dumps({"results": [{**self.row, "category": verdict}]}).encode(), b"", 1)

    def test_audit_uses_host_path_separators_but_rejects_unknown_sources(self):
        for slash in ("/", "\\"):
            row = {**self.row, "filename": self.source_name.replace("\\", slash)}
            self.check_both(0, json.dumps({"results": [row]}).encode(), b"", 0)
        other = {**self.row, "filename": "unrelated.txt"}
        self.check_both(0, json.dumps({"results": [other]}).encode(), b"", 2)

    def test_missing_corrupt_and_failed_reports_are_execution_errors(self):
        for code, data, diagnostic in (
            (0, b"", b"invalid baseline"),
            (0, b"private-value", b""),
            (1, b"", b"private-value"),
            (0, b'{"results":{}}', b""),
            (0, b'{"results":[{}]}', b""),
            (0, json.dumps({"results": [{**self.row, "category": "private-value"}]}).encode(), b""),
        ):
            self.check_both(code, data, diagnostic, 2)


class InstalledHookTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.baseline = Path(quality.SECRET_BASELINE)
        self.original = self.baseline.read_bytes()
        hook = shutil.which("detect-secrets-hook")
        if hook is None:
            self.fail("locked hook is missing")
        self.hook = hook
        self.enterContext(contextlib.chdir(self.enterContext(tempfile.TemporaryDirectory())))
        self.git("init", "-q")
        self.baseline.write_bytes(self.original)
        self.source = Path("sample with spaces.txt")
        self.source.write_text("normal sample\n", encoding="utf-8", newline="\n")
        self.git("add", "--", str(self.source), str(self.baseline))
        self.stderr = self.enterContext(contextlib.redirect_stderr(io.StringIO()))

    def git(self, *args):
        subprocess.run(("git", *args), check=True, capture_output=True)

    def scan(self):
        return quality_secrets.run_scan((self.hook, "--baseline", str(self.baseline)), (".",), subprocess.run)

    def test_missing_file_is_incomplete_even_when_hook_silently_skips_it(self):
        self.source.unlink()
        self.assertEqual(2, self.scan())
        self.assertIn(self.source.name, self.stderr.getvalue())
        self.assertEqual(self.original, self.baseline.read_bytes())

    def test_clean_scan_and_similarly_named_file(self):
        self.assertEqual(0, self.scan())
        similar = Path(self.baseline.name + ".txt")
        similar.write_bytes(self.original)
        self.git("add", "--", str(similar))
        self.assertEqual(1, self.scan())
        self.assertIn(similar.name, self.stderr.getvalue())
        self.assertEqual(self.original, self.baseline.read_bytes())

    def test_unstaged_baseline_is_an_execution_error(self):
        self.baseline.write_bytes(self.original + b" ")
        self.assertEqual(2, self.scan())
        self.assertEqual(self.original + b" ", self.baseline.read_bytes())

    def test_real_line_update_is_confined_to_the_private_baseline(self):
        value = hashlib.sha256(b"fixture").hexdigest()
        self.source.write_text(f'\nexample = "{value}"\n', encoding="utf-8", newline="\n")
        data = json.loads(self.original)
        data["results"] = {
            self.source.name: [
                {
                    "type": "Hex High Entropy String",
                    "filename": self.source.name,
                    "hashed_secret": hashlib.sha1(value.encode(), usedforsecurity=False).hexdigest(),
                    "line_number": 1,
                    "is_secret": False,
                }
            ]
        }
        reviewed = json.dumps(data).encode()
        self.baseline.write_bytes(reviewed)
        self.git("add", "--", str(self.baseline))
        self.assertEqual(3, self.scan())
        self.assertEqual(reviewed, self.baseline.read_bytes())
        self.source.write_text(f'example = "{value}"\n', encoding="utf-8", newline="\n")
        self.assertEqual(0, self.scan())
        self.assertEqual(reviewed, self.baseline.read_bytes())


class ReviewedBaselineTests(unittest.TestCase):
    def test_reviewed_files_exist_and_rows_point_to_their_group(self):
        baseline = json.loads(Path(quality.SECRET_BASELINE).read_bytes())
        for name, findings in baseline["results"].items():
            with self.subTest(name=name):
                # Git and the scanner store paths with the native separator of the review host.
                target = Path(name.replace("\\", "/"))
                self.assertTrue(target.is_file(), name)
                self.assertTrue(target.read_bytes())
                self.assertEqual({name}, {row["filename"] for row in findings})

    def test_reviewed_decisions_still_match_their_source_lines(self) -> None:
        """Check reviewed rows even when a new finding would stop the hook before cleanup."""
        from detect_secrets.core.secrets_collection import SecretsCollection
        from detect_secrets.settings import transient_settings

        baseline = json.loads(Path(quality.SECRET_BASELINE).read_bytes())
        with transient_settings(baseline):
            for name, findings in baseline["results"].items():
                target = Path(name.replace("\\", "/"))
                # Match the hook's first occurrence when an input repeats a value.
                scanned = SecretsCollection()
                scanned.scan_file(str(target))
                observed = {(hit.type, hit.secret_hash, hit.line_number) for _, hit in scanned}
                for row in findings:
                    coordinate = (row["type"], row["hashed_secret"], row["line_number"])
                    with self.subTest(path=str(target), line=row["line_number"], detector=row["type"]):
                        self.assertTrue(row.get("is_secret") is False, "Each baseline finding needs an explicit false-positive verdict.")
                        self.assertTrue(coordinate in observed, "Reviewed finding moved or retired. Check its source and update that row.")
