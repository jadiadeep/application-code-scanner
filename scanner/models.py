"""
Domain models for the scanner.

All domain types are centralized here to enforce a shared vocabulary across
the scanner engine, rules, and reporters. Using dataclasses keeps models
lightweight — no ORM overhead, no serialization magic — while still providing
type safety and immutability via frozen=True.

Design decision: Enums for severity rather than raw strings prevent typos
at the boundary and make exhaustive matching possible.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Optional, Pattern


class Severity(enum.Enum):
    """Severity levels ordered by impact."""

    HIGH = "HIGH"
    MEDIUM = "MED"
    LOW = "LOW"


# Numeric weight for severity-based sorting (higher = more severe).
SEVERITY_WEIGHT: dict[Severity, int] = {
    Severity.HIGH: 3,
    Severity.MEDIUM: 2,
    Severity.LOW: 1,
}


@dataclass(frozen=True)
class Rule:
    """
    A single scanning rule.

    Rules are self-contained: each carries its own pattern, severity, and
    description. This makes the rule registry the single source of truth —
    no mapping tables or registration boilerplate needed elsewhere.
    """

    id: str
    description: str
    severity: Severity
    pattern: Pattern[str]
    file_extensions: Optional[tuple[str, ...]] = None


@dataclass(frozen=True)
class Finding:
    """
    A single finding produced when a rule matches a source line.

    Findings are the output currency of the scanner — consumed by reporters
    and serialized to JSON.
    """

    severity: Severity
    file_path: str
    line: int
    rule_id: str
    message: str
    matched_content: str


@dataclass
class ScanReport:
    """Aggregate report structure written to findings.json."""

    timestamp: str
    scanned_directory: str
    files_scanned: int
    total_findings: int
    summary: dict[str, int]
    findings: list[dict[str, object]]
