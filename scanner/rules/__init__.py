"""Rule registry — aggregates all rule sets into a single ordered list."""

from scanner.rules.high import HIGH_SEVERITY_RULES
from scanner.rules.medium import MEDIUM_SEVERITY_RULES
from scanner.rules.low import LOW_SEVERITY_RULES
from scanner.models import Rule

ALL_RULES: list[Rule] = [
    *HIGH_SEVERITY_RULES,
    *MEDIUM_SEVERITY_RULES,
    *LOW_SEVERITY_RULES,
]

__all__ = [
    "ALL_RULES",
    "HIGH_SEVERITY_RULES",
    "MEDIUM_SEVERITY_RULES",
    "LOW_SEVERITY_RULES",
]
