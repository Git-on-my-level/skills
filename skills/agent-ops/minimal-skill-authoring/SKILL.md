---
name: minimal-skill-authoring
description: "Author lean, portable agent skills: critical, reusable only"
version: 1.1.0
author: David Zhang
license: MIT
metadata:
  tags: [skills, writing, curation, portability, token-efficiency]
  related_skills: [skill-audit, compound-ecosystem]
---

# Minimal Skill Authoring

**When to use:** Author, review, or trim agent skills so they contain only critical, reusable, time-saving guidance—keeping context lean and making every skill portable across machines and harnesses.

## Overview

Every enabled skill's name and short description sits in the system prompt on every turn. A bloated skill wastes context on every session and buries the few rules that actually prevent mistakes.

A great skill answers four questions and cuts everything else:

1. **When should I use this (and when not)?**
2. **What exact commands, config, or workflow should I apply?**
3. **What non-obvious pitfalls would waste time or cause harm if omitted?**
4. **How do I verify success?**

**One-line rule:** If a detail would not change what the next agent does, delete it.

## Catalog Placement (Keep the Always-On Index Small)

As a skill library grows past ~15–20 skills, avoid keeping every specialist always-on in the prompt:

| Tier | What goes here | Examples |
| --- | --- | --- |
| **Always-on spine** | Few high-frequency skills loaded across almost all tasks | `pragmatic-partner-neon`, `review-swarm`, `fix-class-sweep` |
| **Index / router skills** | Thin `index-*` routing tables pointing to specialists | `index-devops`, `index-data`, `index-mobile` |
| **JIT leaves** | Domain specialists loaded on demand when a router points there | `sentry-triage`, `k8s-rollout` |
| **Disabled long-tail** | Rarely used skills kept on disk, out of the default index | One-off domain tools |

Authoring rules under this pattern:
1. Keep `SKILL.md` short (aim for `<= 150–200` lines). Move rare procedures or large reference tables into `references/*.md` loaded just-in-time.
2. Make `description` **trigger-first within 60 characters** (many harnesses truncate skill listings at ~57–60 chars). Put the longer "when to use" paragraph right below the `# Title`.
3. Never grow an index skill into a full runbook—indexes route, leaves execute.

## Keep vs. Cut

**Keep:**
- Clear trigger conditions (when it applies and when it does not).
- Canonical commands, paths, config snippets, and output contracts agents actually need.
- Non-obvious defaults, invariants, and pitfalls learned from real failures.
- Safety boundaries (secrets, destructive actions, scope limits).
- Concrete verification commands with expected success signals.

**Cut:**
- Historical narrative (how you discovered the bug, prior wrong guesses, resolved incident logs).
- Maintainer-only internals unless the target agent must operate them.
- Redundant explanations of standard tools (`git`, `jq`, `curl`).
- Stale task progress, PR numbers, commit SHAs, dates, or one-off outcomes.
- Machine-local ports, tokens, private hostnames, or raw logs/transcripts.

## Split by Audience & Stay Runtime-Neutral

- **Split client vs. operator skills:** If a skill mixes normal usage with service deployment/maintenance, split it (`tool-client` vs. `tool-ops`).
- **Keep skills runtime-neutral:** Put workflow, judgment, safety, and verification in `SKILL.md`; keep harness-specific installation paths, symlinks, and allowlists in your installer or distribution manifest. Never duplicate the same skill text per runtime.

## Never Hardcode the Home Path

A literal `/Users/<name>/...` or `/home/<name>/...` breaks the moment a skill is shared across machines. Use the right portable form for each context:

| Context | Portable form | Why |
| --- | --- | --- |
| Markdown prose / backticks | `~/.local/bin/mytool` | Reads naturally; docs only |
| Unquoted shell | `~/.local/bin/mytool` | Shell expands `~` at word start |
| Double-quoted shell | `"$HOME/.local/bin/mytool"` | `~` does **not** expand inside quotes |
| Single-quoted shell | `"$HOME/..."` *(switch quotes)* | Single quotes suppress all expansion |
| Path with spaces | `"$HOME/Library/Application Support/..."` | Must stay quoted, so must use `$HOME` |
| Python | `Path.home() / ".local" / "bin" / "mytool"` | `$HOME` and `~` are inert in Python strings |
| Python with `~` string | `os.path.expanduser("~/.local/bin/mytool")` | Explicit expansion required |
| Shell default value | `"${VAR:-$HOME/workspace/repo}"` | Preserves override, fixes fallback |
| Shebang line | `#!/usr/bin/env python3` *(see below)* | Shebangs cannot expand `$HOME` or `~` |

Verify after any portability sweep with `python3 -m py_compile` and `bash -n` to catch shell variables accidentally dropped into Python string literals.

### Portable Shebangs for Per-Skill Virtualenvs

A shebang like `#!/Users/<name>/.skills/x/.venv/bin/python` is unportable by construction. Use a portable shebang plus explicit re-exec:

```python
#!/usr/bin/env python3
import os, sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
VENV_PYTHON = SKILL_DIR / ".venv" / "bin" / "python"
if VENV_PYTHON.exists() and Path(sys.executable).resolve() != VENV_PYTHON.resolve():
    os.execv(str(VENV_PYTHON), [str(VENV_PYTHON), os.path.abspath(__file__), *sys.argv[1:]])
```

### Never Commit Machine-Local State Into a Skill

Keep `.venv/`, `__pycache__/`, SQLite databases, run outputs, logs, and caches out of skill directories. Document how to create a virtualenv instead of shipping one, and keep runtime state in `~/.local/state/<skill>/`.

## Put Rules at the Narrowest Scope

- Identity/persona only → system persona file (`SOUL.md`).
- Repo-specific conventions → repo `AGENTS.md` / `CLAUDE.md`.
- Tool/integration policy → that tool's skill or MCP instructions.
- Reusable cross-repo workflow → a class-level skill (with rare detail in `references/`).

## Verification Checklist

- [ ] Reusable beyond the current session with zero stale incidents, dates, or PR numbers.
- [ ] `description` is trigger-first and `<= 60` characters.
- [ ] Zero hardcoded home paths, secrets, tokens, private hostnames, or local state directories.
- [ ] Every command/config snippet is valid and runnable by the target audience.
- [ ] Verification checks prove the intended outcome, not merely that a process ran.
- [ ] Every remaining paragraph would change what the next agent does.
