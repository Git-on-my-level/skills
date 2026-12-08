---
name: skill-audit
description: "Audit a skill catalog: spine, routers, JIT leaves"
version: 1.1.0
author: David Zhang
license: MIT
metadata:
  tags: [skills, audit, curation, cleanup, catalog, token-efficiency]
  related_skills: [minimal-skill-authoring, compound-ecosystem]
---

# Skill Audit

**When to use:** Manual, on-demand audit of an agent skill catalog (Claude Code, Codex, Cursor, Hermes, or shared skill repo) to eliminate trigger overlap, merge redundant skills, trim bloat, and assign compact catalog tiers.

## Overview

Skill collections rot quickly: overlapping triggers compete for the same prompt, stale aliases stay enabled in the system prompt, and long runbooks pile up where lean workflows belong. Run this audit manually when asked to clean up, merge, archive, or reorganize skills—never as an unasked recurring job.

## Boundaries

- **Do not edit upstream/bundled skills** directly unless contributing upstream. Preserve useful local additions in a user skill and reconcile upstream drift cleanly.
- **Keep skills concise and operational.** Long docs, test suites, and broad runbooks belong in a repository, not stuffed into `SKILL.md`.
- **Prefer patching or merging** over creating yet another skill.
- **Recommend before mutating:** Do not silently delete, disable, or rewrite skills during an audit unless the user explicitly asked you to execute cleanup.
- **Never store secrets** or machine-local state in skill files.

## Workflow

### 1. Collect Inventory

List every installed/repo skill across active roots (e.g., `~/.claude/skills`, `~/.agents/skills`, `~/.cursor/skills`, `~/.hermes/skills`, or the skill repository), noting:
- Source (`local`, `hub/tap`, `bundled/upstream`)
- Status (`enabled` vs. `disabled`)
- Line/byte size and usage history if available (e.g., `.usage.json`)
- Any modified bundled skills or drift warnings

Always read candidate `SKILL.md` files directly before recommending a merge or deletion—never judge by filename alone.

### 2. Classify Every Skill

Assign each skill one action:

- `keep` — clear, unique trigger; actively useful; lean.
- `patch` — useful, but missing a key command, pitfall, safety rule, or updated path.
- `merge` — overlaps another skill on the same trigger or workflow phase.
- `disable / archive` — unused or superseded once its unique lessons are folded elsewhere.
- `leave upstream` — bundled/official skill; do not fork casually.
- `reconcile drift` — locally modified bundled skill; extract valuable local rules into a separate skill, then reset the bundled copy.

### 3. Detect Overlap & Merge Safely

Hunt for skills that would both fire on the same user request (especially `setup-foo` vs. `use-foo` siblings or older/newer versions of the same workflow):

1. Read both skills completely.
2. Pick **one canonical survivor** based on clarity, breadth, and usage.
3. Move only unique, verified guidance into the survivor (move rare setup/repair procedures into `references/<topic>.md` with a one-line pointer in `SKILL.md`).
4. **Avoid compatibility shims:** Do not leave empty alias/forwarder skills behind—they keep trigger overlap alive. Delete or archive the absorbed sibling once the survivor is updated and approved.
5. Where two valid adjacent skills remain, add a one-line routing note clarifying which triggers when.

### 4. Assign Compact Catalog Tiers

Classify surviving skills into four tiers so the always-on system prompt stays small:

1. **Spine (always-on):** Few high-frequency skills justified by constant use.
2. **Index routers (`index-*`):** Small routing tables pointing to specialists—never full runbooks.
3. **JIT leaves:** Specialists loaded on demand via router or explicit invocation.
4. **Disabled long-tail:** Default for zero/low-use skills.

Do not bloat the always-on spine to "fix" discoverability—add an index route + thin leaf instead.

## Output Format

Return a scannable audit table followed by the **top 3 highest-impact actions** to take first:

| Skill / Cluster | Current Issue | Recommendation | Tier | Verification |
| --- | --- | --- | --- | --- |

## Verification Checklist

- [ ] Scope matched the intended profile/repository (no unintended cross-profile edits).
- [ ] No upstream/bundled skill was edited directly.
- [ ] Every proposed merge read both full `SKILL.md` files and eliminated trigger ambiguity without leaving compatibility shims.
- [ ] Zero secrets or hardcoded machine paths remain in modified skills.
- [ ] Surviving skills have clear catalog tiers (spine / router / leaf / disabled) and validated frontmatter.
