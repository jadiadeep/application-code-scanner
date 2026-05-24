"""
MEDIUM-severity rules — weakened security posture.

Targets insecure transport and overly permissive CORS configurations.

Pattern notes:
- http:// pattern excludes localhost and 127.0.0.1 since those are legitimate
  in development contexts — a pragmatic tradeoff to reduce noise.
- CORS patterns match both header-style and middleware-style configurations.
"""

import re

from scanner.models import Rule, Severity

MEDIUM_SEVERITY_RULES: list[Rule] = [
    Rule(
        id="insecure-url",
        description="Insecure HTTP URL — data transmitted in cleartext",
        severity=Severity.MEDIUM,
        # Match http:// but exclude localhost / 127.0.0.1
        pattern=re.compile(r"""http://(?!localhost|127\.0\.0\.1)"""),
    ),
    Rule(
        id="broad-cors-header",
        description="Broad CORS policy — allows all origins",
        severity=Severity.MEDIUM,
        pattern=re.compile(r"""Access-Control-Allow-Origin:\s*\*"""),
    ),
    Rule(
        id="broad-cors-middleware",
        description="Broad CORS policy via middleware — allows all origins",
        severity=Severity.MEDIUM,
        pattern=re.compile(r"""cors\(\s*\{\s*origin:\s*["']\*["']"""),
    ),
]
