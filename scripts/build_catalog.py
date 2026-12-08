#!/usr/bin/env python3
"""Build or check CATALOG.json and the generated skill tables in README.md.

Zero third-party dependencies (Python 3.10+ stdlib only).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
CATEGORIES_FILE = ROOT / "CATEGORIES.yaml"
CATALOG_FILE = ROOT / "CATALOG.json"
README_FILE = ROOT / "README.md"

BEGIN_MARKER = "<!-- BEGIN:CATALOG -->"
END_MARKER = "<!-- END:CATALOG -->"


def parse_categories(path: Path) -> list[dict[str, str]]:
    """Parse the simple flat list format in CATEGORIES.yaml without PyYAML."""
    categories: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line == "categories:":
            continue
        if line.startswith("- "):
            if current:
                categories.append(current)
            current = {}
            line = line[2:].strip()
        if ":" in line and current is not None:
            k, v = line.split(":", 1)
            current[k.strip()] = v.strip().strip('"').strip("'")
    if current:
        categories.append(current)
    return categories


def _parse_inline_list(raw: str) -> list[str]:
    inner = raw.strip()
    if inner.startswith("[") and inner.endswith("]"):
        inner = inner[1:-1].strip()
    if not inner:
        return []
    return [item.strip().strip('"').strip("'") for item in inner.split(",") if item.strip()]


def parse_frontmatter(text: str) -> dict[str, object]:
    """Parse SKILL.md YAML frontmatter using stdlib only."""
    if not text.startswith("---\n"):
        raise ValueError("missing opening '---' frontmatter fence")
    m = re.search(r"\n---\s*\n", text[3:])
    if not m:
        raise ValueError("missing closing '---' frontmatter fence")
    block = text[4 : m.start() + 3]

    data: dict[str, object] = {}
    tags: list[str] = []
    related: list[str] = []
    companion_repo = ""

    for raw in block.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            continue
        k, v = stripped.split(":", 1)
        k = k.strip()
        v = v.strip()
        if k in ("name", "description", "version", "author", "license"):
            data[k] = v.strip('"').strip("'")
        elif k == "tags":
            tags = _parse_inline_list(v)
        elif k == "related_skills":
            related = _parse_inline_list(v)
        elif k == "companion_repo":
            companion_repo = v.strip('"').strip("'")

    data["tags"] = tags
    data["related_skills"] = related
    if companion_repo:
        data["companion_repo"] = companion_repo
    return data


def collect_catalog() -> dict[str, object]:
    categories = parse_categories(CATEGORIES_FILE)
    cat_ids = [c["id"] for c in categories]

    skills: list[dict[str, object]] = []
    for skill_md in sorted(SKILLS_DIR.glob("*/*/SKILL.md")):
        category = skill_md.parent.parent.name
        slug = skill_md.parent.name
        text = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        entry: dict[str, object] = {
            "name": fm.get("name", slug),
            "category": category,
            "path": skill_md.relative_to(ROOT).as_posix(),
            "description": fm.get("description", ""),
            "tags": fm.get("tags", []),
            "related_skills": fm.get("related_skills", []),
            "lines": len(text.splitlines()),
        }
        if fm.get("companion_repo"):
            entry["companion_repo"] = fm["companion_repo"]
        skills.append(entry)

    # Sort skills by category order, then name
    cat_order = {cid: idx for idx, cid in enumerate(cat_ids)}
    skills.sort(key=lambda s: (cat_order.get(str(s["category"]), 999), str(s["name"])))

    return {
        "schema_version": 1,
        "repository": "https://github.com/Git-on-my-level/skills",
        "skill_count": len(skills),
        "categories": categories,
        "skills": skills,
    }


def render_readme_section(catalog: dict[str, object]) -> str:
    categories = catalog["categories"]
    skills = catalog["skills"]
    by_cat: dict[str, list[dict[str, object]]] = {}
    for s in skills:  # type: ignore[union-attr]
        by_cat.setdefault(str(s["category"]), []).append(s)

    out: list[str] = [BEGIN_MARKER]
    for cat in categories:  # type: ignore[union-attr]
        cid = cat["id"]
        cat_skills = by_cat.get(cid, [])
        if not cat_skills:
            continue
        out.append(f"### {cat['title']} (`skills/{cid}/`)")
        out.append("")
        out.append(f"_{cat['summary']}_")
        out.append("")
        has_companion = any(s.get("companion_repo") for s in cat_skills)
        if has_companion:
            out.append("| Skill | When to use | Companion repo |")
            out.append("| --- | --- | --- |")
            for s in cat_skills:
                repo = str(s.get("companion_repo", ""))
                repo_cell = f"[{repo.removeprefix('https://github.com/')}]({repo})" if repo else "—"
                out.append(f"| [`{s['name']}`]({s['path']}) | {s['description']} | {repo_cell} |")
        else:
            out.append("| Skill | When to use |")
            out.append("| --- | --- |")
            for s in cat_skills:
                out.append(f"| [`{s['name']}`]({s['path']}) | {s['description']} |")
        out.append("")
    out.append(END_MARKER)
    return "\n".join(out)


def sync_readme(readme_text: str, rendered: str) -> str:
    pattern = re.compile(
        re.escape(BEGIN_MARKER) + r".*?" + re.escape(END_MARKER),
        re.DOTALL,
    )
    if not pattern.search(readme_text):
        raise ValueError(f"README.md missing {BEGIN_MARKER} ... {END_MARKER} markers")
    return pattern.sub(rendered, readme_text, count=1)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build or check CATALOG.json and README.md catalog")
    ap.add_argument("--check", action="store_true", help="Exit nonzero if CATALOG.json or README.md is stale")
    args = ap.parse_args()

    catalog = collect_catalog()
    catalog_json = json.dumps(catalog, indent=2) + "\n"
    rendered = render_readme_section(catalog)
    current_readme = README_FILE.read_text(encoding="utf-8")
    updated_readme = sync_readme(current_readme, rendered)

    if args.check:
        stale = []
        if not CATALOG_FILE.exists() or CATALOG_FILE.read_text(encoding="utf-8") != catalog_json:
            stale.append("CATALOG.json")
        if current_readme != updated_readme:
            stale.append("README.md")
        if stale:
            print(f"STALE: {', '.join(stale)} (run: python3 scripts/build_catalog.py)", file=sys.stderr)
            return 1
        print(f"catalog current ({catalog['skill_count']} skills across {len(catalog['categories'])} categories)")
        return 0

    CATALOG_FILE.write_text(catalog_json, encoding="utf-8")
    README_FILE.write_text(updated_readme, encoding="utf-8")
    print(f"wrote CATALOG.json and updated README.md ({catalog['skill_count']} skills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
