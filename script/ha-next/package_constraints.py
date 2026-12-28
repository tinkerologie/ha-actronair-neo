"""Locate Home Assistant's bundled package_constraints.txt without importing HA."""  # noqa: INP001 - Standalone CLI.

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

CONSTRAINTS_FILENAME = "package_constraints.txt"


def find_package_constraints() -> Path | None:
    """
    Return the resolved path to ``homeassistant/package_constraints.txt``.

    Uses ``importlib.util.find_spec`` so Home Assistant's package directory can
    be inspected immediately after a ``--no-deps`` install without importing
    ``homeassistant`` or its runtime dependencies.
    """
    spec = importlib.util.find_spec("homeassistant")
    if spec is None or not spec.origin:
        return None
    package_dir = Path(spec.origin).resolve().parent
    candidate = (package_dir / CONSTRAINTS_FILENAME).resolve()
    if not candidate.is_relative_to(package_dir) or not candidate.is_file():
        return None
    return candidate


def main() -> int:
    """Print the constraints file path and optionally append it to GITHUB_OUTPUT."""
    constraints = find_package_constraints()
    value = str(constraints) if constraints is not None else ""
    if value:
        sys.stdout.write(f"{value}\n")
    if output := os.environ.get("GITHUB_OUTPUT"):
        with Path(output).open("a", encoding="utf-8") as stream:
            stream.write(f"constraints_file={value}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
