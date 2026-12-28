"""Run the locked secrets hook over complete, Windows-safe tracked-file batches."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable, Iterator, Sequence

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


def run_scan(command: tuple[str, ...], scope: Sequence[str], runner: Runner) -> int:
    """Run all tracked batches and give execution errors precedence over findings."""
    try:
        paths = _tracked_paths(scope, runner)
    except subprocess.CalledProcessError as error:
        print(f"Tracked-file enumeration failed ({error.returncode})", file=sys.stderr)
        return error.returncode if error.returncode != 1 else 2
    except (OSError, ValueError) as error:
        print(f"Tracked-file enumeration failed: {error}", file=sys.stderr)
        return 2

    prefix = (*command, "--")
    result = 0
    for batch in batches(prefix, paths):
        try:
            code = runner((*prefix, *batch), check=False).returncode if batch else 2
        except OSError as error:
            print(f"Secrets hook launch failed: {error}", file=sys.stderr)
            code = 2
        if result in (0, 1):
            result = code or result
    return result
