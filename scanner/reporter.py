"""
Reporter module — formats and persists scan results.

Separating reporting from scanning keeps each module focused: the scanner
produces findings, the reporter consumes them. New output formats (SARIF,
Markdown, HTML) can be added here without touching the scanning logic.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from scanner.models import Finding, Severity, ScanReport
from scanner.engine import build_severity_summary


# ── ANSI color codes ────────────────────────────────────────────────

class _Colors:
    """ANSI escape sequences for terminal coloring."""

    RESET = "\033[0m"
    RED = "\033[31m"
    YELLOW = "\033[33m"
    CYAN = "\033[36m"
    GRAY = "\033[90m"
    GREEN = "\033[32m"
    BOLD = "\033[1m"


def _colorized_severity(severity: Severity) -> str:
    """Map severity to a fixed-width colored label."""
    mapping = {
        Severity.HIGH: f"{_Colors.RED}{_Colors.BOLD}HIGH{_Colors.RESET}",
        Severity.MEDIUM: f"{_Colors.YELLOW}MED {_Colors.RESET}",
        Severity.LOW: f"{_Colors.CYAN}LOW {_Colors.RESET}",
    }
    return mapping[severity]


# ── Console output ──────────────────────────────────────────────────

def print_findings(findings: list[Finding]) -> None:
    """
    Print findings to stdout in a concise, grep-friendly format.

    Format mirrors linter output (eslint, pylint) for natural integration
    with editor problem matchers and CI log parsers.
    """
    if not findings:
        print(f"\n{_Colors.GREEN}✓ No findings detected.{_Colors.RESET}\n")
        return

    print(
        f"\n{_Colors.BOLD}── Scan Results "
        f"──────────────────────────────────{_Colors.RESET}\n"
    )

    for f in findings:
        sev = _colorized_severity(f.severity)
        location = f"{_Colors.GRAY}{f.file_path}:{f.line}{_Colors.RESET}"
        print(f"  {sev}  {location}  {f.message}")

    print()


def print_summary(findings: list[Finding], files_scanned: int) -> None:
    """Print a summary table showing counts by severity."""
    summary = build_severity_summary(findings)

    print(
        f"{_Colors.BOLD}── Summary "
        f"───────────────────────────────────────{_Colors.RESET}"
    )
    print(f"  Files scanned : {files_scanned}")
    print(f"  Total findings: {len(findings)}")
    print(
        f"  {_Colors.RED}HIGH{_Colors.RESET}: {summary[Severity.HIGH.value]}  "
        f"{_Colors.YELLOW}MED{_Colors.RESET}: {summary[Severity.MEDIUM.value]}  "
        f"{_Colors.CYAN}LOW{_Colors.RESET}: {summary[Severity.LOW.value]}"
    )
    print()


# ── JSON report ─────────────────────────────────────────────────────

def write_json_report(
    findings: list[Finding],
    files_scanned: int,
    scanned_directory: str,
    output_path: Path,
) -> None:
    """
    Write the structured JSON report to disk.

    The report follows the ScanReport schema, which is stable enough
    to be consumed by downstream tooling (dashboards, CI gates).
    """
    report = ScanReport(
        timestamp=datetime.now(timezone.utc).isoformat(),
        scanned_directory=scanned_directory,
        files_scanned=files_scanned,
        total_findings=len(findings),
        summary=build_severity_summary(findings),
        findings=[
            {
                "severity": f.severity.value,
                "filePath": f.file_path,
                "line": f.line,
                "ruleId": f.rule_id,
                "message": f.message,
                "matchedContent": f.matched_content,
            }
            for f in findings
        ],
    )

    try:
        with open(output_path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "timestamp": report.timestamp,
                    "scannedDirectory": report.scanned_directory,
                    "filesScanned": report.files_scanned,
                    "totalFindings": report.total_findings,
                    "summary": report.summary,
                    "findings": report.findings,
                },
                fh,
                indent=2,
            )
        print(f"{_Colors.GREEN}✓ Report written to {output_path}{_Colors.RESET}\n")
    except OSError as exc:
        print(f"[error] Failed to write report: {exc}", file=sys.stderr)
