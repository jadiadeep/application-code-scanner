"""
CLI entry point for the scanner.

Responsibilities:
 1. Parse argv for the target directory.
 2. Validate the input.
 3. Wire together engine + reporter.
 4. Exit with appropriate code (0 = clean, 1 = findings or error).

The CLI layer is intentionally thin — it translates user input into
parameters and delegates all logic. This makes the scanner importable
as a library (from scanner.engine import scan) without CLI concerns.
"""

from __future__ import annotations

import sys
from pathlib import Path

from scanner.engine import scan
from scanner.reporter import print_findings, print_summary, write_json_report


_USAGE = """\
\033[1mscanner\033[0m — Lightweight static code analysis for security findings

\033[1mUsage:\033[0m
  scanner <directory>

\033[1mExamples:\033[0m
  scanner ./sample-project
  scanner /absolute/path/to/code

\033[1mOptions:\033[0m
  --help, -h    Show this help message

\033[1mOutput:\033[0m
  Findings are printed to stdout and saved to findings.json
  in the current working directory.
"""


def main(argv: list[str] | None = None) -> int:
    """
    CLI entry point. Returns an exit code (0 = clean, 1 = findings/error).

    Accepts an optional *argv* for testability — defaults to sys.argv[1:].
    """
    args = argv if argv is not None else sys.argv[1:]

    # ── Help / no-args ──────────────────────────────────────────
    if not args or "--help" in args or "-h" in args:
        print(_USAGE)
        return 0 if args else 1

    # ── Resolve target directory ────────────────────────────────
    target_input = args[0]
    target_dir = Path(target_input).resolve()

    if not target_dir.exists():
        print(f"\033[31mError: {target_input} does not exist.\033[0m", file=sys.stderr)
        return 1

    if not target_dir.is_dir():
        print(f"\033[31mError: {target_input} is not a directory.\033[0m", file=sys.stderr)
        return 1

    # ── Run scan ────────────────────────────────────────────────
    print(f"\n\033[90mScanning {target_dir} ...\033[0m")

    findings, files_scanned = scan(target_dir)

    # ── Output ──────────────────────────────────────────────────
    print_findings(findings)
    print_summary(findings, files_scanned)

    output_path = Path.cwd() / "findings.json"
    write_json_report(findings, files_scanned, str(target_dir), output_path)

    return 1 if findings else 0


def cli() -> None:
    """Entry point for the console_scripts wrapper."""
    sys.exit(main())
