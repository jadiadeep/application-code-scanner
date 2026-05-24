# FINDINGS.md — Architecture & Security Analysis

## 1. What rules were implemented?

Fifteen rules across three severity tiers:

### HIGH (7 rules) — Immediate security risks

| Rule | What it detects | Why it's HIGH |
|------|----------------|---------------|
| `hardcoded-secret` | API keys assigned inline | Secrets in source code end up in version history and CI logs. Credential rotation becomes impractical at scale. |
| `hardcoded-password` | Passwords assigned inline | Same credential-leakage risk. Passwords are particularly dangerous because they often grant direct human-level access. |
| `hardcoded-secret-generic` | Generic `secret = "..."` patterns | Catch-all for secret material that doesn't match a more specific rule. |
| `hardcoded-token` | Tokens (JWT, PAT, etc.) | Tokens are bearer credentials — possessing one is equivalent to being authenticated. |
| `dangerous-eval` | `eval()` calls | Arbitrary code execution if input is attacker-controlled. A classic injection vector in JS and Python. |
| `dangerous-exec` | `exec()` calls | Same risk as `eval()`, often used in Python for dynamic code loading. |
| `dangerous-shell-true` | `subprocess.run(..., shell=True)` | Opens a shell interpreter, enabling command injection through string interpolation. |

### MEDIUM (3 rules) — Weakened security posture

| Rule | What it detects | Why it's MEDIUM |
|------|----------------|-----------------|
| `insecure-url` | `http://` URLs (excluding localhost) | Data in transit is unencrypted — vulnerable to eavesdropping and MITM attacks. Not HIGH because exploitation requires network position. |
| `broad-cors-header` | `Access-Control-Allow-Origin: *` | Allows any origin to make credentialed requests, defeating same-origin policy. |
| `broad-cors-middleware` | `cors({ origin: "*" })` | Same risk expressed through middleware configuration. |

### LOW (5 rules) — Code hygiene / pre-production cleanup

| Rule | What it detects | Why it's LOW |
|------|----------------|--------------|
| `debug-mode-enabled` | `debug = true` | Debug mode can expose stack traces, internal state, and performance profiling data. |
| `node-env-development` | `NODE_ENV=development` | Development mode disables security hardening in many frameworks (e.g., Express error pages). |
| `todo-security` | `TODO security` comments | Signals known-but-unfinished security work. Not a vulnerability itself, but a tracking gap. |
| `fixme-auth` | `FIXME auth` comments | Signals incomplete authentication/authorization logic. |
| `temporary-bypass` | `temporary bypass` text | Often indicates a security control was disabled for testing and never re-enabled. |

---

## 2. Possible false positives?

Regex-based scanning trades precision for simplicity. Expected false-positive scenarios:

| Rule | False positive scenario |
|------|------------------------|
| `hardcoded-secret` | Variable named `api_key` assigned a placeholder like `"YOUR_KEY_HERE"` or loaded from env. |
| `hardcoded-password` | Test fixtures with dummy passwords (e.g., `password = "test"`). |
| `dangerous-eval` | Comments mentioning `eval(` or functions named `evaluate(` that regex partially matches. |
| `dangerous-exec` | Python's `exec` used in legitimate metaprogramming (e.g., dynamic ORM model creation). |
| `insecure-url` | Documentation URLs, example URLs in comments, or URLs in Markdown links. |
| `broad-cors-header` | Documentation explaining CORS, not actual header-setting code. |
| `debug-mode-enabled` | Test configuration files where debug mode is intentionally on. |
| `todo-security` | Comments like "TODO: security review complete" (positive mention, not a gap). |
| `temporary-bypass` | Changelog entries describing a past bypass that was already resolved. |

**Mitigation strategies:**
- Rule-level `fileExtensions` filters reduce cross-language noise (e.g., `shell=True` only fires on `.py` files).
- The `http://` rule excludes `localhost` and `127.0.0.1` to avoid flagging local development URLs.
- Future: inline suppression comments (`// scanner-ignore-next-line`) would let developers acknowledge accepted risks.

---

## 3. Possible false negatives?

Patterns the scanner **will miss**:

| Scenario | Why it's missed |
|----------|-----------------|
| Secrets split across multiple lines | Scanner operates line-by-line; multi-line string concatenation is invisible. |
| Obfuscated secrets | Base64-encoded or encrypted-at-rest secrets don't match literal patterns. |
| Secrets in binary files | Binary files are intentionally skipped. An embedded config in a `.jar` or `.wasm` won't be scanned. |
| Dynamic `eval` construction | `const fn = global["ev" + "al"]; fn(input)` bypasses the regex. |
| Framework-specific patterns | Django's `SECRET_KEY` in `settings.py` is caught, but Terraform `sensitive` blocks or Helm `{{ .Values.secret }}` are not. |
| Environment variable leakage | `console.log(process.env.API_KEY)` leaks the secret at runtime but doesn't match a hardcoding pattern. |
| Permissions / file-system issues | Overly permissive file permissions (e.g., `chmod 777`) are not detected. |
| SQL injection, XSS, SSRF | These require understanding data flow (taint analysis), which is beyond regex matching. |

**Mitigation:** An AST-based scanner or integration with language-specific tools (Semgrep, Bandit, ESLint security plugins) would cover semantic patterns.

---

## 4. Future improvements?

Ordered by impact:

1. **Configuration file support** — YAML/JSON config to enable/disable rules, set custom patterns, and configure ignored paths per-project.

2. **Inline suppression** — Support `// scanner-ignore` or `# noqa: scanner` comments so developers can acknowledge accepted risks without removing the rule.

3. **SARIF output** — The Static Analysis Results Interchange Format is consumed by GitHub Advanced Security, Azure DevOps, and other platforms. This would make the scanner CI-native.

4. **AST-based analysis** — For JavaScript/TypeScript (via `@typescript-eslint/parser`) and Python (via `ast` module), understanding code structure would eliminate most false positives and catch dynamic patterns.

5. **Incremental scanning** — Cache file hashes and only re-scan changed files. Critical for monorepo performance.

6. **Custom rule plugins** — Let teams define project-specific rules (e.g., "never import from `@internal/deprecated`") without forking the scanner.

7. **Remediation suggestions** — For each finding, suggest a fix (e.g., "Move this secret to an environment variable and reference `process.env.API_KEY`").

8. **Parallel file processing** — Use worker threads to scan files concurrently. Mainly useful for codebases with 10K+ files.

9. **Language detection** — Identify file language by shebang/content rather than just extension. Handles extensionless scripts and polyglot files.

10. **Git-aware scanning** — Only scan files tracked by Git, automatically respecting `.gitignore`.

---

## 5. Security/privacy concerns of scanning source code?

Scanning source code — even locally — introduces several concerns:

### What the scanner sees
- **Secrets in source files** — The scanner reads file contents containing passwords, API keys, and tokens. The `findings.json` report includes `matchedContent` which contains the matched line. If this report is committed to version control or sent to a logging service, the secrets it was designed to detect get **re-exposed through the report itself**.
  
  **Mitigation:** Redact matched content in reports, or offer a `--redact` flag. The current implementation includes the full matched line for debugging utility — this is a conscious tradeoff.

### Handling reports
- **Report storage** — `findings.json` should be `.gitignore`d (it is, by default). In CI, reports should be stored as ephemeral artifacts with appropriate retention policies, not committed to the repository.

### Regulatory context
- **Compliance scanning** — In regulated industries (finance, healthcare), scanning tools that touch source code may need to be approved through security review. The scanner itself could be a vector if it were compromised (supply-chain attack through a malicious rule).

### Multi-tenant concerns
- **Shared CI runners** — If the scanner runs on shared infrastructure, findings from one project could be visible to other tenants through shared file systems or logging. Isolation (containerized CI, per-project runners) mitigates this.

### Intellectual property
- **Source code exposure** — The scanner processes source code in-memory. If extended with a cloud reporting feature, source code fragments would cross trust boundaries. The current implementation is fully offline — no network calls.

---

## 6. How findings should be prioritized in real companies?

A severity label is a starting point, not a priority. Real-world prioritization considers:

### Prioritization framework

```
Priority = Severity × Exploitability × Asset Value × Exposure
```

| Factor | Questions to ask |
|--------|-----------------|
| **Severity** | What's the worst-case impact if exploited? (data breach, service outage, compliance violation) |
| **Exploitability** | Is the vulnerable code reachable from untrusted input? Is it behind authentication? |
| **Asset value** | Does this code handle PII, financial data, or authentication? Or is it an internal tool? |
| **Exposure** | Is this a public-facing service, an internal API, or a batch job? |
| **Blast radius** | How many users/systems are affected if this is exploited? |

### Practical workflow

1. **Triage immediately:** HIGH findings in code paths reachable from the internet.
2. **Schedule this sprint:** HIGH findings in internal services; MEDIUM findings in public code.
3. **Backlog:** MEDIUM findings in internal code; all LOW findings.
4. **Suppress with justification:** Findings in test fixtures, documentation, and intentional configurations (document the rationale).

### Organizational practices

- **Security champions** in each team own triage for their codebase.
- **SLA-based remediation:** HIGH = 48 hours, MEDIUM = 2 weeks, LOW = next quarter.
- **Trend tracking:** Track finding counts over time. A rising trend in HIGH findings signals systemic issues (missing security training, weak code review).
- **Integration with vulnerability management:** Scanner findings should feed into the same tracking system as penetration test results and dependency vulnerability alerts (e.g., Jira, DefectDojo).
- **Risk acceptance process:** Some findings are intentional (e.g., `debug = true` in a development-only config). These should be formally accepted and documented, not silently ignored.
