"""
HIGH-severity rules — immediate security risks.

Targets hardcoded credentials and dangerous function calls.

Pattern design notes:
- Secret patterns use word boundaries and require an assignment operator
  to reduce false positives from variable declarations without values.
- Dangerous function patterns look for the call-site signature (opening paren)
  to avoid matching comments or string mentions.
- Case-insensitive where the keyword may appear in any casing (secrets).
- Case-sensitive for language-specific constructs (eval, exec, shell=True).
"""

import re

from scanner.models import Rule, Severity

HIGH_SEVERITY_RULES: list[Rule] = [
    Rule(
        id="hardcoded-secret",
        description="Possible hardcoded secret",
        severity=Severity.HIGH,
        # Matches: api_key = "...", API_KEY="...", apiKey = '...'
        pattern=re.compile(
            r"""\b(api_key|apikey|api[-_]?secret)\s*[=:]\s*['"`].+['"`]""",
            re.IGNORECASE,
        ),
    ),
    Rule(
        id="hardcoded-password",
        description="Possible hardcoded password",
        severity=Severity.HIGH,
        pattern=re.compile(
            r"""\b(password|passwd|pwd)\s*[=:]\s*['"`].+['"`]""",
            re.IGNORECASE,
        ),
    ),
    Rule(
        id="hardcoded-secret-generic",
        description="Possible hardcoded secret",
        severity=Severity.HIGH,
        pattern=re.compile(
            r"""\b(secret|secret_key|secretkey)\s*[=:]\s*['"`].+['"`]""",
            re.IGNORECASE,
        ),
    ),
    Rule(
        id="hardcoded-token",
        description="Possible hardcoded token",
        severity=Severity.HIGH,
        pattern=re.compile(
            r"""\b(token|access_token|auth_token)\s*[=:]\s*['"`].+['"`]""",
            re.IGNORECASE,
        ),
    ),
    Rule(
        id="dangerous-eval",
        description="Use of eval() — potential code injection vector",
        severity=Severity.HIGH,
        pattern=re.compile(r"""\beval\s*\("""),
        file_extensions=(".js", ".ts", ".py"),
    ),
    Rule(
        id="dangerous-exec",
        description="Use of exec() — potential code injection vector",
        severity=Severity.HIGH,
        pattern=re.compile(r"""\bexec\s*\("""),
        file_extensions=(".js", ".ts", ".py"),
    ),
    Rule(
        id="dangerous-shell-true",
        description="shell=True in subprocess — command injection risk",
        severity=Severity.HIGH,
        pattern=re.compile(r"""shell\s*=\s*True"""),
        file_extensions=(".py",),
    ),
]
