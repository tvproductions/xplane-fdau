"""Regression controls for the Windows tracked-file scanner."""

from __future__ import annotations

import subprocess
import unittest
from unittest.mock import Mock

from tools import quality

SCAN = quality.COMMANDS["security"][1]


def units(args):
    return len(subprocess.list2cmdline(args).encode("utf-16-le")) // 2 + 1


def git_result(data, code=0):
    return subprocess.CompletedProcess(("git",), code, stdout=data, stderr=b"")


class TrackedCommandTests(unittest.TestCase):
    def test_realistic_windows_inventory_scans_every_path_once(self):
        paths = [f"tracked file {i:04d}.txt" for i in range(1000)]
        paths += ["-option", "suite/\U0001f6e9.txt", "a\nb", 'a"b', "end slash \\"]
        paths.append("a" * (42455 - units((*SCAN.command, *paths)) - 1))
        self.assertEqual(42455, units((*SCAN.command, *paths)))
        observed = []

        def runner(command, **kwargs):
            if command[0] == "git":
                self.assertIn("-z", command)
                return git_result(("\0".join(paths) + "\0").encode())
            self.assertLessEqual(units(command), 24000)
            observed.extend(command[command.index("--") + 1 :])
            return subprocess.CompletedProcess(command, 0, b"", b"")

        self.assertEqual(0, quality.run_steps([SCAN], runner))
        self.assertEqual(paths, observed)

    def test_empty_failed_and_malformed_inventories_do_not_scan(self):
        for response in (git_result(b""), git_result(b"x", 7), git_result(b"\xff\0"), git_result(b"unfinished")):
            with self.subTest(response=response):
                runner = Mock(return_value=response)
                self.assertEqual(response.returncode or 2, quality.run_steps([SCAN], runner))
                runner.assert_called_once()

    def test_exact_limit_and_overflow_do_not_drop_later_paths(self):
        from tools import quality_secrets

        prefix = ("scanner", "a b", "--")
        exact = "x" * (24000 - units(prefix) - 1)
        oversized = exact[:-1] + "\U0001f6e9"
        self.assertEqual(24000, units((*prefix, exact)))
        self.assertEqual([(exact,), (), ("last",)], list(quality_secrets.batches(prefix, [exact, oversized, "last"])))

    def test_errors_and_findings_do_not_stop_later_batches(self):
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
            return subprocess.CompletedProcess(command, code, b"", b"")

        self.assertEqual(2, quality.run_steps([SCAN], runner))
        self.assertEqual(paths, calls)
