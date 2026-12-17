---
name: model-trace-tuning
description: "Per-model trace audit & prompt tuning on new model/drift"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [model-tuning, traces, prompts, hooks, audit, evaluation]
  related_skills: [pragmatic-partner-neon, fix-class-sweep, minimal-skill-authoring, self-improving-loops]
---

# Model Trace Tuning

**When to use:** A new model joins your agent stack, a model's role changes, token spend or failure rates drift, or the human keeps steering one model the same way. Audit real traces per model family, then change the smallest instruction surface that fixes each verified failure.

## Overview

Prompt tuning from vibes adds rules nobody needed and misses the ones that matter. This playbook anchors on spend, measures behavior from your own agent logs, deep-reads real transcripts per model family, and lands each fix in exactly one of five instruction layers. Every change ships with a before number and a 7-day readback target.

Bundled:

| File | Use |
| --- | --- |
| `scripts/jit_context_hook.py` | Stdlib-only, fail-open `SessionStart` hook for Claude Code and Codex: injects tiny per-model and per-runner markdown slices (layer 3) |
| `references/model-counterweights.md` | Observed failure patterns and copy-paste counterweights per frontier model family |

## When to Use

- A new model or model version is routed to any tier, harness, or reviewer seat.
- One model's share of 7-day spend, non-cache-read tokens, fail/cancel rate, compaction rate, or tool-error rate moves sharply.
- The same human correction ("too long", "you didn't ask", "simpler", "stop waiting") repeats across sessions.
- Before editing global agent instructions, a harness adapter, or a reviewer prompt "for model X".

**Not for:** a single bad run (debug that run), or a product bug that only looks like model behavior.

## Workflow

### 1. Anchor to token spend

Rank models over a trailing window (`7d`) by **total** and by **non-cache-read** tokens (uncached input + output). A model that is small in total can rank #2 in uncached input: no-op wakeups that reload full histories, or polling loops, show up only there. Record each number with its window and a timestamp. Audit the models that carry the spend first.

### 2. Quantify per-model distributions

Pull run-level data from whatever your harnesses keep locally (SQLite state DBs, JSONL transcripts, OpenTelemetry spans, task-queue history). Build one scorecard row per model:

| Metric | Why it matters |
| --- | --- |
| completion / fail / cancel-or-interrupt rate | reliability and human patience |
| compaction rate | context bloat (raw stdout, huge test logs, marathon threads) |
| tool-error rate, top error classes | mis-scoped searches, wrong tool names, permission denials |
| output tokens per run, reply length p50/p90 | verbosity and walls of text |
| duration p50/p90, idle-watchdog kills | synchronous waits, polling |
| human follow-ups per run | how often the human had to steer |
| role violations (e.g. a leaf worker spawning subagents) | instruction adherence |

Keep collector outputs in a scratch directory outside any repo: they hold transcript text.

### 3. Deep-read transcripts per model family

- Read 10–30 real transcripts per family (fan out one read-only reader per family if you are a lead). Each finding needs a count, 2–3 concrete trace pointers, a root cause, and whether an instruction for it already exists (then it is a placement or wording problem, not a gap).
- **Scrub false positives before counting.** Keyword and full-text hits match injected `AGENTS.md`/system text, bot or dispatcher prompts posing as the "user", and the agent quoting rules back. Child sessions owned by the harness are not role violations; check the session origin.
- Separate **routing failures** (wrong model for the job) from **behavior failures**. Fix routing first: a rule cannot make a model good at a job it should not hold.

### 4. Map each verified failure to one layer (5-layer JIT)

Pick the lowest-blast-radius layer that still reaches every affected session:

| # | Layer | Loads | Put here |
| --- | --- | --- | --- |
| 1 | **Universal core** (global agent instructions) | every turn, every model | invariants true for all models; never a model name |
| 2 | **Pure model-family adapter** (per-harness instruction file) | every session of that family | 3–5 lines of family psychology true in every repo and runner |
| 3 | **`SessionStart` exact-model / runner hook** | once per session, only on match | one model's or one runner's quirk, role caps, harness-specific tool traps |
| 4 | **Repo `AGENTS.md`** | sessions in that repo | commands, paths, test scope, repo gotchas |
| 5 | **Reactive `PreToolUse` hook / runtime permission / tool description** | only when the tool is called | any repeated tool misuse; zero upfront tokens |

```
verified failure
  ├─ every model, every runner?        → 1 core      (rare; delete something first)
  ├─ one family, every repo/runner?    → 2 adapter   (≤5 lines)
  ├─ one model+role, or one runner?    → 3 SessionStart slice / routing / reviewer prompt
  ├─ one repo?                         → 4 AGENTS.md
  └─ one tool-call shape?              → 5 hook denial message / permission / tool description
```

Delete stale or contradicting rules before adding new ones, and name what each new rule replaces. For layer 3, install `scripts/jit_context_hook.py` (see its `--help`) with slices like `models/<family>.md` and `runners/<runner>.md` of ≤6 lines each.

### 5. Set readback targets, then ship

- For each change write `metric: today → target (7d)` from the same collector, e.g. `compaction 16% → <5%`, `scope cancel 10% → <3%`, `worker-subagent violations 72/10d → 0`.
- Ship one themed change per instruction repo; arm the 7-day readback (owner, date, exact queries) and re-run the same collectors then. Revert any rule that did not move its number.

## Common Pitfalls

- **Dumping everything into core.** Core loads on every turn of every agent; adding there means deleting there.
- **Single-model quirks in a family file.** One adapter serves several models; keep it to family psychology and put one model's role quirk in layer 3.
- **Counting regex hits as findings.** Injected instruction text and bot prompts inflate counts.
- **Rules for a routing bug.** If a model fails at a job it should not hold, change the route.
- **Prose where a hook works.** A denial message at tool time beats a paragraph read every turn.
- **Adding without deleting.** A new rule beside its contradicting predecessor confuses the model.
- **Numbers without windows.** Every rate or count carries its window (`/day`, `7d`, `14d`).
- **Blocking hooks.** A `SessionStart` hook that can hang or crash blocks every session: keep it fail-open, offline, and limited to a few tiny file reads.
- **Committing traces.** Collector outputs hold transcript text and secrets; they stay in scratch.

## Verification Checklist

- [ ] Spend ranking (total and non-cache-read, `7d`) recorded with timestamp.
- [ ] Scorecard row per audited model from the same collectors you will use for readback.
- [ ] Each failure mode backed by deep-read traces, false positives scrubbed, routing failures split out.
- [ ] Each fix placed in exactly one layer, with what it replaces.
- [ ] `SessionStart` hook passes `python3 scripts/jit_context_hook.py --self-test` and a real-input smoke test.
- [ ] `today → target (7d)` written per change; readback owner and date armed.
- [ ] No raw traces, secrets, or private data committed anywhere.
