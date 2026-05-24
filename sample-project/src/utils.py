"""
Sample Python utility — intentionally contains security anti-patterns.
"""
import subprocess
import os


DB_PASSWORD = "admin123"
password = "changeme"
secret = "top-secret-key"

# temporary bypass of certificate validation for testing
VERIFY_SSL = False


def run_command(user_input: str) -> str:
    """Execute a shell command — dangerous pattern."""
    result = subprocess.run(user_input, shell=True, capture_output=True, text=True)
    return result.stdout


def evaluate_expression(expr: str):
    """Evaluate arbitrary expression — code injection risk."""
    return eval(expr)


def execute_code(code: str):
    """Execute arbitrary code — extremely dangerous."""
    exec(code)


def get_config():
    api_key = "AKIAIOSFODNN7EXAMPLE"
    token = "ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    return {
        "api_key": api_key,
        "debug": True,
    }


if __name__ == "__main__":
    print(get_config())
