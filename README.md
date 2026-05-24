# Scanner

A production-quality CLI tool for lightweight static code analysis, focused on security and code-quality findings.

Scanner recursively traverses source files, applies regex-based rules to detect risky patterns (hardcoded secrets, dangerous functions, insecure configurations), and generates structured reports.

**Built with Python 3.10+ — zero external dependencies.**

---

## Quick Start

```bash
# 1. Navigate to the project
cd Scanner

# 2. Create a virtual environment and activate it
python3 -m venv .venv
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install the scanner package
pip install -e .

# 5. Run against the included sample project
scanner ./sample-project
```

That's it. You'll see colored console output and a `findings.json` report in your current directory.

---

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Python      | 3.10+   |
| pip         | 21+     |

No external dependencies — the scanner uses only the Python standard library.

---

## Installation

### Option A — Virtual environment + requirements.txt (recommended)

```bash
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows

# Install dependencies from requirements.txt
pip install -r requirements.txt

# Install the scanner package in editable mode
pip install -e .

# Now you can run:
scanner ./sample-project
```

### Option B — Direct editable install

```bash
pip install -e .
```

This installs the `scanner` command globally (or in your active virtualenv) and points it at the source code so edits take effect immediately.

### Option C — Run without installing

```bash
python -m scanner ./sample-project
```

Uses Python's `-m` flag to run the package directly — no `pip install` needed.

---

## How to Run

### Scan a directory

```bash
scanner ./sample-project
```

### Scan any folder on your system

```bash
scanner /absolute/path/to/codebase
```

### Run without installing (module mode)

```bash
python -m scanner ./sample-project
```

### Show help

```bash
scanner --help
```

---

## Example Output

```
Scanning /Users/you/scanner/sample-project ...

── Scan Results ──────────────────────────────────

  HIGH  src/config.js:13      Possible hardcoded password
  HIGH  src/config.js:18      Possible hardcoded secret
  HIGH  src/config.js:19      Possible hardcoded token
  HIGH  src/config.js:23      Possible hardcoded secret
  HIGH  src/database.ts:14    Possible hardcoded password
  HIGH  src/server.js:31      Use of eval() — potential code injection vector
  HIGH  src/utils.py:9        Possible hardcoded password
  HIGH  src/utils.py:10       Possible hardcoded secret
  HIGH  src/utils.py:18       shell=True in subprocess — command injection risk
  HIGH  src/utils.py:24       Use of eval() — potential code injection vector
  HIGH  src/utils.py:29       Use of exec() — potential code injection vector
  HIGH  src/utils.py:33       Possible hardcoded secret
  HIGH  src/utils.py:34       Possible hardcoded token
  MED   README.md:16          Insecure HTTP URL — data transmitted in cleartext
  MED   src/config.js:17      Insecure HTTP URL — data transmitted in cleartext
  MED   src/server.js:12      Broad CORS policy via middleware
  MED   src/server.js:18      Broad CORS policy — allows all origins
  MED   src/server.js:40      Insecure HTTP URL — data transmitted in cleartext
  LOW   README.md:13          Security-related TODO found
  LOW   README.md:14          Auth-related FIXME found
  LOW   README.md:15          Temporary bypass detected
  LOW   src/database.ts:17    Security-related TODO found
  LOW   src/database.ts:18    Temporary bypass detected
  LOW   src/server.js:11      Auth-related FIXME found
  LOW   src/server.js:22      Security-related TODO found
  LOW   src/utils.py:12       Temporary bypass detected

── Summary ───────────────────────────────────────
  Files scanned : 6
  Total findings: 26
  HIGH: 13  MED: 5  LOW: 8

✓ Report written to findings.json
```

### Exit Codes

| Code | Meaning |
|------|---------|
| `0`  | Scan completed — no findings |
| `1`  | Findings detected or an error occurred |

Exit code 1 on findings makes the scanner CI-gate friendly.

---

## Generated Report (`findings.json`)

After every scan, a structured JSON report is written:

```json
{
  "timestamp": "2026-05-24T21:15:26.054Z",
  "scannedDirectory": "/path/to/sample-project",
  "filesScanned": 6,
  "totalFindings": 26,
  "summary": { "HIGH": 13, "MED": 5, "LOW": 8 },
  "findings": [
    {
      "severity": "HIGH",
      "filePath": "src/config.js",
      "line": 13,
      "ruleId": "hardcoded-password",
      "message": "Possible hardcoded password",
      "matchedContent": "password = \"SuperSecret123!\","
    }
  ]
}
```

---

## Supported Rules

### HIGH Severity (7 rules)

| Rule ID | Description | Pattern |
|---------|-------------|---------|
| `hardcoded-secret` | Hardcoded API key/secret | `api_key = "..."`, `apikey = "..."` |
| `hardcoded-password` | Hardcoded password | `password = "..."`, `passwd = "..."` |
| `hardcoded-secret-generic` | Generic secret assignment | `secret = "..."`, `secret_key = "..."` |
| `hardcoded-token` | Hardcoded token | `token = "..."`, `access_token = "..."` |
| `dangerous-eval` | `eval()` call — code injection risk | `eval(` (JS/TS/Python only) |
| `dangerous-exec` | `exec()` call — code injection risk | `exec(` (JS/TS/Python only) |
| `dangerous-shell-true` | `shell=True` in subprocess | `shell=True` (Python only) |

### MEDIUM Severity (3 rules)

| Rule ID | Description | Pattern |
|---------|-------------|---------|
| `insecure-url` | HTTP URL (cleartext transport) | `http://` (excludes localhost) |
| `broad-cors-header` | Wildcard CORS header | `Access-Control-Allow-Origin: *` |
| `broad-cors-middleware` | Wildcard CORS middleware config | `cors({ origin: "*" })` |

### LOW Severity (5 rules)

| Rule ID | Description | Pattern |
|---------|-------------|---------|
| `debug-mode-enabled` | Debug mode left on | `debug = true` |
| `node-env-development` | NODE_ENV set to development | `NODE_ENV=development` |
| `todo-security` | Security TODO comment | `TODO ... security` |
| `fixme-auth` | Auth FIXME comment | `FIXME ... auth` |
| `temporary-bypass` | Temporary bypass comment | `temporary bypass` |

### Scanned File Types

`.js` `.ts` `.py` `.env` `.json` `.md` `.yaml` `.yml` `.jsx` `.tsx`

### Ignored Directories

`.git` `node_modules` `dist` `build` `__pycache__` `.venv` `venv`

---

## Architecture Overview

```
Scanner/
├── scanner/                # Python package (business logic)
│   ├── __init__.py         # Package metadata + version
│   ├── __main__.py         # python -m scanner support
│   ├── cli.py              # CLI entry point — argv parsing, wiring
│   ├── engine.py           # Core engine — file traversal + rule matching
│   ├── reporter.py         # Output formatting — console + JSON
│   ├── models.py           # Domain models (Rule, Finding, ScanReport)
│   ├── rules/
│   │   ├── __init__.py     # Rule registry — aggregates all rule sets
│   │   ├── high.py         # HIGH severity rules (7 rules)
│   │   ├── medium.py       # MEDIUM severity rules (3 rules)
│   │   └── low.py          # LOW severity rules (5 rules)
│   └── utils/
│       ├── __init__.py     # Utility barrel export
│       └── files.py        # File traversal + binary detection
├── sample-project/         # Intentionally vulnerable test target
├── requirements.txt        # Dependency manifest (industry standard)
├── pyproject.toml          # Python packaging config
├── .gitignore              # Git ignore rules
├── README.md
└── FINDINGS.md
```

### Key Design Decisions

1. **Thin CLI layer**: `cli.py` only parses args and wires modules. The scanner is importable as a library (`from scanner.engine import scan`) for programmatic use in CI pipelines, editor plugins, or test suites.

2. **Self-contained rules**: Each `Rule` dataclass carries its own pattern, severity, description, and file-extension filter. Adding a rule means editing one file — no registration boilerplate.

3. **Severity-partitioned rule files**: Rules are split by severity (`high.py`, `medium.py`, `low.py`) so teams can own tiers independently. Changes to LOW rules won't cause merge conflicts with HIGH rule edits.

4. **Separation of scanning and reporting**: The engine produces `list[Finding]`; reporters consume it. Adding SARIF, Markdown, or HTML output requires no changes to the engine.

5. **Zero external dependencies**: Only the Python standard library is used. No pip dependencies, no version conflicts, no supply-chain risk.

6. **Binary file detection**: A null-byte heuristic (same approach Git uses) prevents regex-matching against compiled artifacts — avoiding false positives and wasted CPU.

7. **Frozen dataclasses**: `Finding` and `Rule` are immutable (`frozen=True`), preventing accidental mutation and making data flow predictable.

---

## GitHub Safety

**Yes, this project is safe to push to GitHub.** Here's why:

- The `sample-project/` folder contains **intentionally fake secrets** (e.g., `SuperSecret123!`, `sk-abc123def456`). These are **dummy values designed for testing** — they don't grant access to anything.
- `findings.json` is in `.gitignore` so scan reports (which echo matched lines) are never committed.
- `.venv/` and `__pycache__/` are gitignored.
- The scanner itself contains **no credentials, no API keys, no tokens**.

**Best practices if you adapt this for real codebases:**

1. Never commit real `findings.json` files — they may contain matched secret values.
2. Add a note in your `sample-project/README.md` clarifying all secrets are fake.
3. Consider using GitHub's built-in secret scanning as a second layer.
4. If adding real-world test cases later, use obviously fake values (e.g., `AKIAIOSFODNN7EXAMPLE`).

---

## Scalability — How It Could Improve

| Area | Current State | Future Improvement |
|------|---------------|-------------------|
| File processing | Sequential | Worker pool (`concurrent.futures.ProcessPoolExecutor`) for 10K+ file codebases |
| Rule matching | Regex per-line | AST-based analysis for semantic patterns (taint tracking, data flow) |
| Configuration | Hardcoded | YAML/JSON config file for rule enable/disable, custom patterns, ignore paths |
| Incremental scans | Full rescan | Hash-based caching — only rescan changed files |
| Output formats | Console + JSON | SARIF for GitHub Advanced Security, Markdown for PRs, HTML dashboard |
| Suppression | None | Inline `# scanner-ignore` comments for accepted risks |

---

## False Positive Expectations

| Rule | Expected false positive scenario |
|------|----------------------------------|
| `hardcoded-secret` | Variable named `api_key` with placeholder value like `"YOUR_KEY_HERE"` |
| `hardcoded-password` | Test fixtures with dummy passwords |
| `dangerous-eval` | Comments mentioning `eval(` or functions named `evaluate(` |
| `insecure-url` | Documentation URLs, example URLs in comments |
| `debug-mode-enabled` | Test configs where debug mode is intentionally on |

---

## Assumptions

- Source files are UTF-8 encoded (with `errors="replace"` fallback for mixed encodings).
- Lines are `\n`-delimited.
- Findings are line-scoped; multi-line patterns are out of scope.
- The scanner runs on the developer's machine or in CI.

## Tradeoffs

| Decision | Benefit | Cost |
|----------|---------|------|
| Regex-based scanning | Simple, fast, language-agnostic | Cannot understand code semantics |
| Sync I/O | Simple control flow, easy error handling | Blocks on large directories (acceptable for CLI) |
| No config file | Zero setup — just point at a directory | Cannot disable rules without code changes |
| Per-line matching | Accurate line numbers | Cannot detect multi-line patterns |
| Zero dependencies | No supply-chain risk | Must implement from stdlib |
| Exit code 1 on findings | CI-gate friendly | May be unexpected locally |


