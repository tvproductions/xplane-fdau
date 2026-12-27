"""Run the v1 wire protocol from a single manifest path."""

from __future__ import annotations

import sys
from pathlib import Path

from ._runner import run_manifest


def main() -> int:
    """Use status 2 and empty stdout for invocation or corpus failure."""
    if len(sys.argv) != 2:
        return 2
    status, output = run_manifest(Path(sys.argv[1]))
    if output:
        sys.stdout.buffer.write(output)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
