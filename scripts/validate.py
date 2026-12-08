#!/usr/bin/env python3
"""Validate all skills, catalog sync, and public-safety invariants.

Zero third-party dependencies (Python 3.10+ stdlib only).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from build_catalog import CATEGORIES_FILE, ROOT, SKILLS_DIR, parse_categories, parse_frontmatter

MAX_DESC_LEN = 60
MAX_FILE_CHARS = 100_000

SECRET_PATTERNS = [
    (re.compile(r"github_pat_[A-Za-z0-9_]{10,}"), "GitHub PAT"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "GitHub classic token"),
    (re.compile(r"tskey-[A-Za-z0-9-]+"), "Tailscale auth key"),
    (re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"), "Private key block"),
]

# Guard against accidentally leaking personal machine paths or private fleet names
PRIVATE_PATTERNS = [
    (re.compile(r"/Users/[A-Za-z0-9._-]+/"), "hardcoded macOS /Users/<name>/ path"),
    (re.compile(r"/Volumes/Ephemeral/"), "machine-specific /Volumes/Ephemeral/ path"),
    (re.compile(r"tail76ea03\.ts\.net", re.I), "private tailnet domain"),
    (re.compile(r"\bdazheng\b", re.I), "personal username"),
    (re.compile(r"\b(?:basedhardware|scalingforever)\b", re.I), "private org/domain reference"),
    (re.compile(r"\b(?:m1-mac-studio|m5-mbp|m4-air|m4-mac-mini|pve3|git-01)\b", re.I), "private host name"),
    (re.compile(r"\b(?:davids-skill-hub|hostctl-config|omi-workspace|vibespace)\b", re.I), "private repo/workspace name"),
    (re.compile(r"\bSCA-\d+\b"), "private issue tracker key"),
]


def main() -> int:
    errors: list[str] = []

    categories = parse_categories(CATEGORIES_FILE)
    valid_cats = {c["id"] for c in categories}
    if not valid_cats:
        errors.append("CATEGORIES.yaml defines no categories")

    # Ensure every category dir under skills/ is declared in CATEGORIES.yaml
    for cat_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
        if cat_dir.name not in valid_cats:
            errors.append(f"undeclared category directory: skills/{cat_dir.name} (add to CATEGORIES.yaml)")

    seen_names: dict[str, Path] = {}
    skill_files = sorted(SKILLS_DIR.glob("*/*/SKILL.md"))
    if not skill_files:
        errors.append("no SKILL.md files found under skills/<category>/<name>/")

    for path in skill_files:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if len(text) > MAX_FILE_CHARS:
            errors.append(f"{rel}: exceeds {MAX_FILE_CHARS} chars")
        try:
            fm = parse_frontmatter(text)
        except ValueError as exc:
            errors.append(f"{rel}: {exc}")
            continue

        name = str(fm.get("name", "")).strip()
        desc = str(fm.get("description", "")).strip()
        if not name:
            errors.append(f"{rel}: missing frontmatter 'name'")
        elif name != path.parent.name:
            errors.append(f"{rel}: frontmatter name '{name}' != directory '{path.parent.name}'")
        if name in seen_names:
            errors.append(f"{rel}: duplicate skill name '{name}' (already in {seen_names[name]})")
        else:
            seen_names[name] = path

        if not desc:
            errors.append(f"{rel}: missing frontmatter 'description'")
        elif len(desc) > MAX_DESC_LEN:
            errors.append(f"{rel}: description is {len(desc)} chars (max {MAX_DESC_LEN}): {desc!r}")

        if not fm.get("license"):
            errors.append(f"{rel}: missing frontmatter 'license'")

        if not re.search(r"^# .+", text, re.MULTILINE):
            errors.append(f"{rel}: missing top-level '# Title' heading")

    # Validate related_skills references point to existing skills in this repo
    for path in skill_files:
        rel = path.relative_to(ROOT).as_posix()
        fm = parse_frontmatter(path.read_text(encoding="utf-8"))
        for r in fm.get("related_skills", []):  # type: ignore[union-attr]
            if r not in seen_names:
                errors.append(f"{rel}: related_skills references unknown skill '{r}'")

    # Scan all tracked/repo text files (excluding this validator script itself) for leaks
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if ".git" in path.parts or path.resolve() == Path(__file__).resolve():
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(ROOT).as_posix()
        for pat, label in SECRET_PATTERNS + PRIVATE_PATTERNS:
            for m in pat.finditer(content):
                line_no = content.count("\n", 0, m.start()) + 1
                errors.append(f"{rel}:{line_no}: leaked {label}: {m.group(0)!r}")

    # Check CATALOG.json and README.md sync
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_catalog.py"), "--check"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        errors.append(res.stderr.strip() or res.stdout.strip() or "build_catalog.py --check failed")

    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"OK: validated {len(skill_files)} skills, catalog sync, and privacy guards")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
