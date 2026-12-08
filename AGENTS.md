# AGENTS.md — `Git-on-my-level/skills`

Guidance for AI agents browsing, installing, or contributing to this public skills repository.

## Fast Discovery (For Agents)

Read [`CATALOG.json`](CATALOG.json) first—one file lists every category, skill slug, 60-char trigger description, tags, relative path, and optional companion repository URL. Load only the specific `skills/<category>/<skill-name>/SKILL.md` you need.

## Repository Layout

```text
CATEGORIES.yaml                           # Declarative category order, titles, and taglines
CATALOG.json                              # Generated machine-readable skill index (do not hand-edit)
README.md                                 # Human index (catalog tables auto-synced from CATEGORIES.yaml + skills/)
skills/<category>/<skill-name>/SKILL.md   # Canonical skill definition
skills/<category>/<skill-name>/references/ # Optional deep-dive docs loaded just-in-time
scripts/build_catalog.py                  # Syncs CATALOG.json and README.md catalog section
scripts/validate.py                       # Validates frontmatter, lengths, schema, catalog sync, and privacy guards
```

## Adding a New Skill

1. Pick an existing category in `CATEGORIES.yaml` (or add a new category entry there first).
2. Create `skills/<category>/<skill-name>/SKILL.md` with valid frontmatter:

```yaml
---
name: skill-name
description: "Trigger keywords first, 60 chars max"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [tag-one, tag-two]
  related_skills: []
  companion_repo: "" # optional GitHub URL for tools/ skills
---
```

3. Keep skills **portable, concise, and public-safe**:
   - No hardcoded home paths (`/Users/<name>/...`), private hostnames, tailnet URLs, company-internal ticket IDs, or secrets.
   - Keep `description` <= 60 characters, trigger-first.
   - Keep `SKILL.md` focused on workflow, pitfalls, and verification; move rare procedures to `references/`.
4. Regenerate the catalog and run validation:

```bash
python3 scripts/build_catalog.py
python3 scripts/validate.py
```

## Validation Gate

Every PR and push runs `python3 scripts/validate.py` via GitHub Actions. Always run it locally before committing.
