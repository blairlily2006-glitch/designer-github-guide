#!/usr/bin/env python3
"""Rebuild showcase2026/manifest.json from one JSON file per project."""

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("showcase2026")
PROJECTS = ROOT / "projects"
OUT = ROOT / "manifest.json"


def load_validator():
    path = Path(__file__).with_name("showcase2026_validate.py")
    spec = importlib.util.spec_from_file_location("showcase2026_validate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    validator = load_validator()
    items = []
    errors = []
    checked = set()
    for path in sorted(PROJECTS.glob("*.json"), key=lambda item: item.name.lower()):
        project_id = path.stem
        login = validator.login_of(project_id)
        if login not in checked:
            checked.add(login)
            errors.extend(validator.validate_login(login))
        item = json.loads(path.read_text(encoding="utf-8"))
        if project_id != login and isinstance(item, dict):
            item = {"id": project_id, **item}
        items.append(item)

    if errors:
        print("\n".join(errors))
        return 1

    items.sort(key=lambda item: (item["login"].lower(), item.get("id", "")))
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(items)} projects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
