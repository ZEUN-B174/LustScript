#!/usr/bin/env python3
"""Cross-shell launcher for running `python -m lustyx` with an explicit package root."""

import runpy
import sys


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: py_launcher.py <package_root> [lustyx_args...]")
    pkg_root = sys.argv.pop(1)
    if pkg_root and pkg_root not in sys.path:
        sys.path.insert(0, pkg_root)
    sys.argv = ["lustyx", *sys.argv[1:]]
    runpy.run_module("lustyx", run_name="__main__")


if __name__ == "__main__":
    main()
