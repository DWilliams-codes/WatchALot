#!/usr/bin/env python3
"""Run deterministic Watchalot agent-kit verification without installs."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class VerificationError(RuntimeError):
    """Reports a deterministic prerequisite or child-process failure."""


def run(command: list[str], *, cwd: Path = ROOT) -> None:
    """Run one local check and propagate its exact nonzero status."""
    completed = subprocess.run(command, cwd=cwd, check=False)
    if completed.returncode:
        raise SystemExit(completed.returncode)


def verify(harness_only: bool) -> None:
    """Run the harness first and current unit tests without assuming an app stack."""
    if sys.version_info < (3, 11):
        raise VerificationError(
            f"Python 3.11 or newer is required; found {sys.version.split()[0]}."
        )
    print("==> Watchalot deterministic harness", flush=True)
    run([sys.executable, "scripts/validate-harness.py"])
    if harness_only:
        print("Watchalot harness-only verification passed.")
        return
    print("==> Watchalot verification unit tests", flush=True)
    run([sys.executable, "-m", "unittest", "scripts/test_verify.py"])
    runtime_python = ROOT / ".venv" / "Scripts" / "python.exe"
    if not runtime_python.is_file():
        raise VerificationError(".venv/Scripts/python.exe is required for the local MVP checks.")
    print("==> Watchalot Django checks", flush=True)
    run([str(runtime_python), "backend/manage.py", "check"])
    run([str(runtime_python), "backend/manage.py", "makemigrations", "--check", "--dry-run"])
    run([str(runtime_python), "-m", "compileall", "-q", "backend"])
    run([str(runtime_python), "-m", "coverage", "run", "backend/manage.py", "test", "core.tests"])
    run([str(runtime_python), "-m", "coverage", "report", "--fail-under=85"])
    print("==> Watchalot React checks", flush=True)
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    for command in ([npm, "--prefix", "frontend", "ls", "--all", "--json", "--loglevel=silent"], [npm, "--prefix", "frontend", "run", "lint"], [npm, "--prefix", "frontend", "run", "test:coverage"], [npm, "--prefix", "frontend", "run", "build"]):
        run(command)
    print("Watchalot agent-kit verification passed.")


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Accept the cross-platform flag plus the PowerShell alias."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--harness-only", "-HarnessOnly", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        verify(parse_args(sys.argv[1:] if argv is None else argv).harness_only)
    except VerificationError as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
