#!/usr/bin/env python3
"""Check a Roblox project folder against a small JSON rules file."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", "__pycache__"}


def load_config(path: Path) -> dict[str, list[str]]:
    try:
        data: Any = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"cannot read config {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    result: dict[str, list[str]] = {}
    for key in ("required_paths", "forbidden_paths", "required_extensions"):
        value = data.get(key, [])
        if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
            raise ValueError(f"{key} must be a list of non-empty strings")
        result[key] = value
    return result


def files_below(root: Path):
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS or part.startswith(".") for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            yield path


def check(root: Path, config: dict[str, list[str]]) -> list[tuple[bool, str]]:
    results: list[tuple[bool, str]] = []
    for relative in config["required_paths"]:
        target = root / relative
        ok = target.exists()
        results.append((ok, f"required path {relative}: {'found' if ok else 'MISSING'}"))
    for relative in config["forbidden_paths"]:
        target = root / relative
        ok = not target.exists()
        results.append((ok, f"forbidden path {relative}: {'absent' if ok else 'PRESENT'}"))
    found_extensions = {p.suffix.lower() for p in files_below(root)}
    for extension in config["required_extensions"]:
        normalized = extension.lower() if extension.startswith(".") else f".{extension.lower()}"
        ok = normalized in found_extensions
        results.append((ok, f"required extension {normalized}: {'found' if ok else 'MISSING'}"))
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="project folder to check")
    parser.add_argument("--config", type=Path, default=Path("roblox-project-check.json"), help="rules JSON (default: ./roblox-project-check.json)")
    args = parser.parse_args()
    root = args.project.resolve()
    config_path = args.config if args.config.is_absolute() else root / args.config
    if not root.is_dir():
        print(f"error: project folder does not exist: {root}", file=sys.stderr)
        return 2
    try:
        config = load_config(config_path)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    results = check(root, config)
    for ok, message in results:
        print(f"{'PASS' if ok else 'FAIL'}  {message}")
    failed = sum(not ok for ok, _ in results)
    print(f"\n{len(results) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
