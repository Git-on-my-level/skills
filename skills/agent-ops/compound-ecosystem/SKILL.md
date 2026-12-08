---
name: compound-ecosystem
description: "Delegate by model strength and turn agent misses into rules"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [coordinator, delegation, skills, compounding, multi-agent]
  related_skills: [minimal-skill-authoring, skill-audit]
---

# Compound Ecosystem

**When to use:** Coordinator judgment for two recurring jobs: calibrating how tightly you brief another agent based on its capability, and compounding repeated agent failures into durable rules that future agents actually load.

## Overview

Two chronic failures show up in multi-agent setups:
1. **Mis-calibrated delegation:** micro-managing a stronger model (blocking it from spotting a better design or repo invariant) or under-specifying a weaker/cheaper model (causing drift and rework).
2. **Uncompounded failures:** writing long incident postmortems in places no future agent reads, so the exact same mistake repeats next week.

## When to Use

- Before delegating coding, design, or review work to a subagent or external coding CLI.
- When a delegated worker stops on a permission boundary, a prescribed plan, or an artificial constraint you wrote.
- When asked to meta-improve an agent workflow, cut human interrupts, or compound a repeated failure into durable guidance.

Not for ordinary product code edits, deployment gates, or spinning up a new status tracker.

## Workflow

### 1. Match the Leash to the Delegatee's Strength

Before launching a worker, classify the delegatee relative to the task:

- **Stronger model (handed implementation, review, or second-opinion design because it has higher judgment):**
  - Give **outcome, evidence, and real safety boundaries only**.
  - Explicitly invite it to **improve or reject your plan**, including repo-required artifacts you did not name (tests, docs, registries).
  - Do **not** prescribe exact files, regexes, thresholds, or "do exactly these 6 steps."
- **Weaker or cheaper model (handed scoped execution or mechanical sweeps):**
  - Give a **tight leash**: prescribe the exact change, name explicit **out-of-scope / non-goals**, and point to the stronger model's approved plan if one exists.
- **Over-leash recovery:** If a worker stops because of a boundary *you* wrote, resume **that existing session** with a widened outcome rather than spawning a fresh agent with a longer checklist.

*Note:* Real safety boundaries (no production data mutation, no force-push, no secret exposure) are never a leash. A leash is prescribing *how* to implement or forbidding files the repo legitimately requires.

### 2. Respect Explicit Access Boundaries

- Match permissions to the task: a read-only review and a coding task need different access.
- On a permission stop, inspect the exact blocked operation before continuing—never widen a global CLI allowlist as a lazy workaround.

### 3. Drive to the Authorized Outcome

- Self-drive means reaching the **authorized outcome**, not stopping at the first artifact. An open or red PR is not done.
- Continue the same owner and the same PR when iterating; widen only side effects the operator explicitly authorized.
- When escalating a failure to a stronger delegatee, pass the outcome, failing evidence, and permission to reject the current approach—not a micromanaged patch.

### 4. Compound Repeated Misses Into Rules That Actually Load

Run this when the same failure class hits twice (or once if the operator flags it as a serious footgun). Skip if a loaded skill already covers it.

1. **Distill to one sentence + one acceptance test:** Write one crisp rule naming the recurring failure and one test case a future agent could fail. Leave out incident logs, dates, hostnames, and session IDs.
2. **Place the one-liner where it loads at decision time:** A rule buried in an unopened leaf file does not compound. Put the short trigger line in the skill or `AGENTS.md` loaded *before* the decision; keep deeper explanation in a linked skill or `references/`.
3. **Resolve contradictions directly:** When two skills conflict, the stricter-looking one is often the footgun. Fix the conflict rather than stacking a third rule on top.
4. **No second state store:** Do not invent a new board, cron, or tracker just to remember a lesson. Judgment lives in skills/instructions; enforcement lives in an existing CI check or regression test.

## Common Pitfalls

- Sending `"do exactly steps 1–8"` to a frontier model you hired for its judgment.
- Writing a 3-paragraph postmortem with dates and ticket numbers into a skill instead of one durable rule.
- Adding a rule to a leaf document that no agent loads before taking the action.
- Widening global tool allowlists instead of diagnosing a specific permission stop.

## Verification Checklist

- [ ] Stronger-model briefs specify outcome, evidence, safety boundaries, and an explicit *improve-or-reject* invite.
- [ ] Weaker-model briefs specify exact scope, explicit `Non-goals`, and concrete verification commands.
- [ ] Any newly compounded rule is concise, incident-free, and placed where agents actually load it before the decision.
- [ ] Permission boundaries were respected without widening global allowlists.
