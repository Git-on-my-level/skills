# Skills

Battle-tested AI agent skills distilled from running a 24/7 multi-model autonomous engineering fleet.

Every skill here uses standard `SKILL.md` format (compatible with **Claude Code**, **Codex**, **Cursor**, **Hermes**, **Antigravity**, and any `SKILL.md`-aware harness), has zero private or machine-specific assumptions, and is kept intentionally lean so it changes agent behavior without bloating context.

<p align="center">
  <img src="docs/media/skills-repo/skills-repo-readme.gif" alt="Turn a repeated prompt into a portable skill, install it, and use it across five coding agents" width="800">
</p>

[See how Neon challenges a three-week rollout plan](skills/partner/pragmatic-partner-neon/README.md) and identifies what can safely ship in one change.

---

## Quick Install

### Install with `skills` CLI (Claude Code, Codex, Cursor, etc.)

```bash
# Install all skills (interactive picker)
npx skills add Git-on-my-level/skills

# Install a single skill (example: pragmatic-partner-neon)
npx skills add Git-on-my-level/skills --skill pragmatic-partner-neon
```

### Copy a single skill manually

```bash
# Claude Code (~/.claude/skills), Codex (~/.agents/skills), Cursor (~/.cursor/skills), or Hermes (~/.hermes/skills)
git clone --depth 1 https://github.com/Git-on-my-level/skills.git /tmp/skills
cp -R /tmp/skills/skills/partner/pragmatic-partner-neon ~/.claude/skills/
```

### For AI Agents Browsing This Repo

Read [`CATALOG.json`](CATALOG.json) first for a single-file machine-readable index of all categories, trigger descriptions, tags, paths, and companion repositories.

---

## Skill Catalog

<!-- BEGIN:CATALOG -->
### Partner & Alignment (`skills/partner/`)

_Interactive thinking, first-principles reframing, and decisive human-agent collaboration._

| Skill | When to use |
| --- | --- |
| [`pragmatic-partner-neon`](skills/partner/pragmatic-partner-neon/SKILL.md) | Decisive, first-principles partner mode for human sessions |

### Engineering & Reliability (`skills/engineering/`)

_Codebase audits, failure-class sweeps, subsystem convergence, rollout guards, and issue hygiene._

| Skill | When to use |
| --- | --- |
| [`codebase-audit`](skills/engineering/codebase-audit/SKILL.md) | Whole-codebase structural audit, not diff review |
| [`fix-class-sweep`](skills/engineering/fix-class-sweep/SKILL.md) | Cluster repeat fixes by contract; one wholesale remedy |
| [`guard-scripts`](skills/engineering/guard-scripts/SKILL.md) | Guard script: watcher that trips rollback or fallback |
| [`issue-forge`](skills/engineering/issue-forge/SKILL.md) | Write prescriptive, code-grounded engineering issues |
| [`issue-sweep`](skills/engineering/issue-sweep/SKILL.md) | Triage an issue backlog: close, keep or escalate |
| [`review-swarm`](skills/engineering/review-swarm/SKILL.md) | Audit a recent merge window with verified reviewers |
| [`subsystem-convergence`](skills/engineering/subsystem-convergence/SKILL.md) | Converge a repeatedly failing subsystem to one owner |

### Agent Ops & Meta-Skills (`skills/agent-ops/`)

_Autonomous improvement loops, delegation compounding, quota leverage, and skill catalog hygiene._

| Skill | When to use | Companion repo |
| --- | --- | --- |
| [`compound-ecosystem`](skills/agent-ops/compound-ecosystem/SKILL.md) | Delegate by model strength and turn agent misses into rules | — |
| [`minimal-skill-authoring`](skills/agent-ops/minimal-skill-authoring/SKILL.md) | Author lean, portable agent skills: critical, reusable only | — |
| [`model-trace-tuning`](skills/agent-ops/model-trace-tuning/SKILL.md) | Per-model trace audit & prompt tuning on new model/drift | — |
| [`quota-burn`](skills/agent-ops/quota-burn/SKILL.md) | Spend expiring model quota on zero-risk read-only work | — |
| [`self-improving-loops`](skills/agent-ops/self-improving-loops/SKILL.md) | Cron or standing job meant to improve: loop standard | [Git-on-my-level/self-improving-agent-ecosystem](https://github.com/Git-on-my-level/self-improving-agent-ecosystem) |
| [`skill-audit`](skills/agent-ops/skill-audit/SKILL.md) | Audit a skill catalog: spine, routers, JIT leaves | — |

### Companion Tool Skills (`skills/tools/`)

_Ready-to-use skills pairing agents with standalone open-source CLIs and workflows._

| Skill | When to use | Companion repo |
| --- | --- | --- |
| [`avo-lite`](skills/tools/avo-lite/SKILL.md) | Evaluator-gated unattended improvement loops (AVO-lite) | [Git-on-my-level/avo-lite](https://github.com/Git-on-my-level/avo-lite) |
| [`decision-mill`](skills/tools/decision-mill/SKILL.md) | Human decides or labels many items fast: decision-mill | [Git-on-my-level/decision-mill](https://github.com/Git-on-my-level/decision-mill) |
| [`page`](skills/tools/page/SKILL.md) | Page the human's phone: done, failed, blocked, urgent | [Git-on-my-level/agent-pager](https://github.com/Git-on-my-level/agent-pager) |
| [`secret-handoff`](skills/tools/secret-handoff/SKILL.md) | Share a secret via a one-time zkr link without seeing it | [Git-on-my-level/zk-relay](https://github.com/Git-on-my-level/zk-relay) |

<!-- END:CATALOG -->

---

## Repository Structure

```text
CATEGORIES.yaml                           # Declarative category registry (order, title, tagline)
CATALOG.json                              # Auto-generated machine-readable index for agents
README.md                                 # Auto-synced human catalog
AGENTS.md                                 # Guide for AI agents browsing or contributing
skills/
  └── <category>/<skill-name>/
      ├── SKILL.md                        # Core workflow, pitfalls, and verification checklist
      └── references/                     # Optional deep-dive docs loaded just-in-time
scripts/
  ├── build_catalog.py                    # Syncs CATALOG.json and README.md
  └── validate.py                         # Validates frontmatter, lengths, links, and leak guards
```

## Extending This Repo

- **Add a skill:** Create `skills/<category>/<skill-name>/SKILL.md` (frontmatter `description` <= 60 chars, trigger-first), then run:
  ```bash
  python3 scripts/build_catalog.py && python3 scripts/validate.py
  ```
- **Add a category:** Add an entry to [`CATEGORIES.yaml`](CATEGORIES.yaml), place your skill under `skills/<new-category>/<skill-name>/SKILL.md`, and run the same two commands.

See [`AGENTS.md`](AGENTS.md) for full authoring conventions.

## License

[MIT](LICENSE)
