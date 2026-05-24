"""
LOW-severity rules — code hygiene and pre-production cleanup.

Targets debug leftovers, development configurations, and security-related TODOs.
These findings are informational but important for pre-release audits.
"""

import re

from scanner.models import Rule, Severity

LOW_SEVERITY_RULES: list[Rule] = [
    Rule(
        id="debug-mode-enabled",
        description="Debug mode enabled — may leak internal state in production",
        severity=Severity.LOW,
        pattern=re.compile(r"""\bdebug\s*=\s*true\b""", re.IGNORECASE),
    ),
    Rule(
        id="node-env-development",
        description="NODE_ENV set to development",
        severity=Severity.LOW,
        pattern=re.compile(r"""NODE_ENV\s*=\s*['"]?development['"]?"""),
    ),
    Rule(
        id="todo-security",
        description="Security-related TODO found",
        severity=Severity.LOW,
        pattern=re.compile(r"""TODO[\s:]+.*security""", re.IGNORECASE),
    ),
    Rule(
        id="fixme-auth",
        description="Auth-related FIXME found",
        severity=Severity.LOW,
        pattern=re.compile(r"""FIXME[\s:]+.*auth""", re.IGNORECASE),
    ),
    Rule(
        id="temporary-bypass",
        description="Temporary bypass detected — may weaken security controls",
        severity=Severity.LOW,
        pattern=re.compile(r"""temporary\s+bypass""", re.IGNORECASE),
    ),
]
