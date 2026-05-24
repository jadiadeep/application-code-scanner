"""
Core scanning engine.

Responsibilities:
 1. Traverse the file tree (delegated to utils/files).
 2. For each file, apply every applicable rule line-by-line.
 3. Collect and return findings sorted by severity, then file path, then line.

Design decisions:
 - Line-by-line regex: simple, predictable, and sufficient for the patterns
   we detect. Multi-line patterns would require AST-based analysis.
 - Rules carry optional file_extensions filters so language-specific rules
   (e.g. shell=True) don't fire on irrelevant file types.
 - File read errors are caught per-file so one unreadable file doesn't
   abort the entire scan.
"""

from __future__ import annotations

import sys
from pathlib import Path

from scanner.models import Finding, Rule, Severity, SEVERITY_WEIGHT
from scanner.rules import ALL_RULES
from scanner.utils.files import collect_files, is_binary_file


def _rule_applies_to_file(rule: Rule, file_path: Path) -> bool:
    """Check whether a rule applies to a given file based on its extension filter."""
    if rule.file_extensions is None:
        return True
    ext = file_path.suffix.lower()
    return ext in rule.file_extensions


def _scan_single_file(
    file_path: Path,
    relative_to: Path,
    rules: list[Rule],
) -> list[Finding]:
    """Scan a single file against all applicable rules."""
    findings: list[Finding] = []
    rel_path = str(file_path.relative_to(relative_to))

    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"[warn] Cannot read file {rel_path}: {exc}", file=sys.stderr)
        return findings

    lines = content.split("\n")

    for line_number_0, line in enumerate(lines):
        line_number = line_number_0 + 1  # 1-based

        for rule in rules:
            if not _rule_applies_to_file(rule, file_path):
                continue

            if rule.pattern.search(line):
                findings.append(
                    Finding(
                        severity=rule.severity,
                        file_path=rel_path,
                        line=line_number,
                        rule_id=rule.id,
                        message=rule.description,
                        matched_content=line.strip(),
                    )
                )

    return findings


def _sort_key(finding: Finding) -> tuple[int, str, int]:
    """Sort findings by severity (HIGH first), then file path, then line number."""
    return (
        -SEVERITY_WEIGHT[finding.severity],  # Negate so HIGH comes first
        finding.file_path,
        finding.line,
    )


def scan(
    target_dir: Path,
    *,
    rules: list[Rule] | None = None,
    ignored_dirs: frozenset[str] | None = None,
    included_extensions: frozenset[str] | None = None,
) -> tuple[list[Finding], int]:
    """
    Run a full scan against the target directory.

    Returns:
        A tuple of (sorted findings list, count of files scanned).
    """
    effective_rules = rules if rules is not None else list(ALL_RULES)

    collect_kwargs: dict = {}
    if ignored_dirs is not None:
        collect_kwargs["ignored_dirs"] = ignored_dirs
    if included_extensions is not None:
        collect_kwargs["included_extensions"] = included_extensions

    files = collect_files(target_dir, **collect_kwargs)
    all_findings: list[Finding] = []
    scanned_count = 0

    for file_path in files:
        if is_binary_file(file_path):
            continue

        scanned_count += 1
        file_findings = _scan_single_file(file_path, target_dir, effective_rules)
        all_findings.extend(file_findings)

    all_findings.sort(key=_sort_key)
    return all_findings, scanned_count


def build_severity_summary(findings: list[Finding]) -> dict[str, int]:
    """Build a severity breakdown from a list of findings."""
    return {
        Severity.HIGH.value: sum(1 for f in findings if f.severity == Severity.HIGH),
        Severity.MEDIUM.value: sum(1 for f in findings if f.severity == Severity.MEDIUM),
        Severity.LOW.value: sum(1 for f in findings if f.severity == Severity.LOW),
    }
