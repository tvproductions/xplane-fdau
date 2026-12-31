"""Behavioral tests for the locked four-check routine gate."""

from __future__ import annotations

import subprocess
import unittest
from unittest.mock import patch

from tools import quality


class QualityToolTests(unittest.TestCase):
    @patch.object(quality.quality_secrets, "_readable", return_value=True)
    def test_tracked_scan_outcomes(self, readable) -> None:
        from tests.test_quality_secrets import finding

        paths = [str(i) * 13000 for i in range(3)]
        statuses_set = (((0, 0, 0), 0), ((1, 3, 4), 3), ((7, 2, 3), 7))
        for statuses, expected in statuses_set:
            with self.subTest(statuses=statuses):
                executed = []
                codes = iter(statuses)

                def runner(command, executed=executed, codes=codes, **kwargs):
                    if command[0] == "git":
                        return subprocess.CompletedProcess(command, 0, stdout=("\0".join(paths) + "\0").encode())
                    executed.append(command[-1])
                    status = 0 if command == ("report",) else next(codes)
                    return subprocess.CompletedProcess(command, status, finding(command[-1]) if status == 1 else b"", b"")

                steps = (quality.COMMANDS["security"][1], quality.Step("report", ("report",)))
                self.assertEqual(expected, quality.run_steps(steps, runner))
                self.assertEqual(paths + (["report"] if not expected else []), executed)
        self.assertEqual(3 * len(statuses_set), readable.call_count)

    def test_routine_executes_exactly_four_locked_checks(self) -> None:
        executed = []

        def runner(command, **kwargs):
            executed.append(command)
            return subprocess.CompletedProcess(command, 0, stdout="")

        self.assertEqual(0, quality.run_steps(quality.CHECK_STEPS, runner))
        prefix = ("uv", "run", "--locked", "--all-groups")
        scopes = ("src/xplane_fdau", "tests", "tools", ".codex/skills")
        self.assertEqual(
            [
                (*prefix, "ruff", "check", *scopes),
                (*prefix, "ruff", "format", "--check", *scopes),
                (*prefix, "ty", "check"),
                (*prefix, "unittest-parallel", "-s", "tests", "-t", ".", "--buffer", "-j", "4"),
            ],
            executed,
        )

    def test_routine_failure_stops_without_running_later_checks(self) -> None:
        for failed_at in range(4):
            with self.subTest(failed_at=failed_at):
                executed = []

                def runner(command, failed_at=failed_at, executed=executed, **kwargs):
                    executed.append(command)
                    return subprocess.CompletedProcess(command, 7 if len(executed) - 1 == failed_at else 0, stdout="")

                self.assertEqual(7, quality.run_steps(quality.CHECK_STEPS, runner))
                self.assertEqual(failed_at + 1, len(executed))

    def test_standalone_unittest_remains_available(self) -> None:
        executed = []

        def runner(command, **kwargs):
            executed.append(command)
            return subprocess.CompletedProcess(command, 0, stdout="")

        self.assertEqual(0, quality.run_steps(quality.COMMANDS["test"], runner))
        self.assertEqual([("uv", "run", "--locked", "--all-groups", "unittest-parallel", "-s", "tests", "-t", ".", "--buffer", "-j", "4")], executed)

    def test_coverage_uses_the_full_suite_with_branch_measurement_and_existing_floor(self) -> None:
        (step,) = quality.COMMANDS["coverage"]
        self.assertEqual(
            (*quality.COMMANDS["test"][0].command, "--coverage-branch", "--coverage-source", "src/xplane_fdau", "--coverage-fail-under", "40"),
            step.command,
        )

    def test_deep_analysis_is_absent_from_routine_invocations(self) -> None:
        commands = [word for step in quality.CHECK_STEPS for word in step.command]
        for tool in ("bandit", "detect-secrets", "interrogate", "vulture", "coverage", "xenon", "lizard", "gz-mindload", "pip-audit"):
            self.assertNotIn(tool, commands)
