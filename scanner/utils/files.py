"""
File system utilities — traversal, filtering, and binary detection.

Uses synchronous I/O intentionally: the scanner is a short-lived CLI process,
and sync traversal is simpler to reason about for error handling. For very
large codebases, an async/streaming approach would be more appropriate.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Directories to skip during traversal.
DEFAULT_IGNORED_DIRS: frozenset[str] = frozenset(
    {".git", "node_modules", "dist", "build", "__pycache__", ".venv", "venv"}
)

# File extensions to include in scanning.
DEFAULT_INCLUDED_EXTENSIONS: frozenset[str] = frozenset(
    {".js", ".ts", ".py", ".env", ".json", ".md", ".yaml", ".yml", ".jsx", ".tsx"}
)


def collect_files(
    root: Path,
    *,
    ignored_dirs: frozenset[str] = DEFAULT_IGNORED_DIRS,
    included_extensions: frozenset[str] = DEFAULT_INCLUDED_EXTENSIONS,
) -> list[Path]:
    """
    Recursively collect all scannable file paths under *root*.

    Respects ignore-list and extension filters. Returns absolute paths
    sorted for deterministic output ordering.
    """
    results: list[Path] = []

    try:
        entries = sorted(root.iterdir())
    except PermissionError as exc:
        print(f"[warn] Cannot read directory {root}: {exc}", file=sys.stderr)
        return results
    except OSError as exc:
        print(f"[warn] Cannot read directory {root}: {exc}", file=sys.stderr)
        return results

    for entry in entries:
        if entry.is_dir():
            if entry.name in ignored_dirs:
                continue
            results.extend(
                collect_files(entry, ignored_dirs=ignored_dirs, included_extensions=included_extensions)
            )
        elif entry.is_file():
            ext = entry.suffix.lower()
            if ext in included_extensions:
                results.append(entry)
            # Handle dotfiles like .env that have no "extension" in the suffix sense
            elif entry.name.startswith(".") and f".{entry.name.split('.')[-1]}" in included_extensions:
                results.append(entry)

    return results


def is_binary_file(file_path: Path, sample_size: int = 8192) -> bool:
    """
    Heuristic binary-file detection.

    Reads the first *sample_size* bytes and checks for null bytes — a simple
    but effective filter used by Git itself. Prevents regex-matching against
    compiled artifacts or media files that slipped through extension filtering.
    """
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(sample_size)
    except OSError:
        return False  # Let the scanner handle the read error later.

    return b"\x00" in chunk
