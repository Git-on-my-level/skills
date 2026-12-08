---
name: self-improving-loops
description: "Cron or standing job meant to improve: loop standard"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [loops, cron, self-improvement, receipts, monitoring]
  related_skills: [avo-lite, guard-scripts]
  companion_repo: "https://github.com/Git-on-my-level/self-improving-agent-ecosystem"
---

# Self-Improving Loops: Make Every Loop Prove Its Effect

**When to use:** Use whenever a cron or standing agent job is supposed to improve a metric over time. Wrap it in the loop standard: manifest, structured receipt, durable ledger, and progress budget.

## Overview

A **loop** is any scheduled job that exists to move a metric over time—fixing production errors, draining a PR queue, cutting cost, or hill-climbing latency. The standard makes one claim testable: **every loop proves its effect with receipts, not vibes.**

Reference implementation: [`Git-on-my-level/self-improving-agent-ecosystem`](https://github.com/Git-on-my-level/self-improving-agent-ecosystem) (`scripts/loop` runner, lite schema, `docs/adoption-lite.md`).

## Is This Job a Loop?

A scheduled job is a loop if it has all three:

1. **A goal metric it claims to move** (error rate, queue depth, $/day, latency, bytes reclaimed)—not just activity it performs.
2. **Repeats on a schedule** and could run indefinitely.
3. **Takes or proposes actions** intended to move that metric.

A job that only reports (a digest) or only restarts a service is a monitor, not a loop—unless humans are expected to *act* on its reports until a number improves, in which case it is an `observe_propose` loop. When in doubt, give it a manifest; the cost is ~15 lines.

## The Three Archetypes

| Archetype | Unit of work | Progress is | Examples |
| --- | --- | --- | --- |
| `optimize` | A candidate change | An accepted candidate that beat the scored baseline | Perf, memory, or battery hill-climbs (`avo-lite`) |
| `maintain` | A queue item | Item merged/resolved/superseded with outcome verified | Prod error fixer, PR queue drain, flaky test repair |
| `observe_propose` | A signal | Proposal accepted or finding resolved | Cost research, anomaly monitor, canary watch |

Compose them: `observe_propose` feeds a `maintain` queue; `maintain` triggers `optimize` on anything with a repeatable scorer.

## The Receipt Contract

Every tick ends with one machine-readable line on stdout:

```text
LOOP_RECEIPT {"loop":"<id>","run":"<iso8601>","outcome":"acted|measured|no_op|infra_error","effects":[{"ref":"<url>","metric_before":<n|null>,"metric_after":<n|null>}],"open_items":<n>,"oldest_open_days":<n>,"preflight":{"<bin>":true}}
```

- `acted` — changed something; `effects` carries the change (PR/issue URL + metric delta).
- `measured` — re-measured the goal metric; `effects` carries before/after. A measurement counts as progress **only** when `metric_after` moved toward the goal beyond noise; an unchanged re-measurement is a health signal, not progress.
- `no_op` — nothing to do. Honest, healthy, and **never progress**.
- `infra_error` — could not do the job (missing binary, expired credential, unreadable source). A missing or invalid receipt counts as `infra_error`, never ok.

The receipt is the tick's **final** stdout line—the last one wins, and a malformed receipt invalidates the tick.

## Adopting: Manifest + Wrapper (~15 Lines)

```json
{
  "schema_version": 1,
  "loop": "example-watch",
  "host": "<hostname>",
  "archetype": "maintain",
  "goal_metric": "median minutes from alert to resolved",
  "authority": "pr",
  "ledger": "~/.local/state/loops/example-watch/receipts.jsonl",
  "effect_probe": "re-run the alert-age query after each merge; deltas go in effects",
  "finisher": "issue closed or superseded; else escalate",
  "progress_budget_seconds": 604800,
  "stop_rule": "2 stalled escalations with no accepted change -> pause and ask the owner",
  "requires": ["git", "gh"]
}
```

Wrap an existing scheduled command:

```sh
exec "$HOME/.local/bin/loop" tick "$HOME/.config/loops/example-watch.json" -- /path/to/existing-tick.sh
```

`loop tick` logs the `PATH` it saw, preflights `requires` (exiting nonzero before side effects if any binary is missing), runs the command, appends the receipt to the ledger, computes `last_effect_at` and stall state, prints `LOOP_STALLED ...` once on transition, and exits nonzero on `infra_error`.

Keep ledgers and helper scripts on **durable paths** (`~/.local/state/loops/<loop-id>/` or inside a repo)—never in ephemeral scratch or sweepable worktrees.

## Battle-Tested Lessons

- **Re-measuring is not improving.** An `optimize` loop that only re-measures a slow field metric runs out of candidates and turns into a noisy watcher. Give `optimize` loops a fast local/bench scorer for candidates and use the field metric only to confirm.
- **Merged is not improved.** Merging 10 PRs while the dominant production error count stays flat means the fixes were stranded or incomplete. Every loop needs an `effect_probe` that re-measures *after* changes ship, and a "verified" fix that recurs must reopen.
- **Exit 0 is not progress.** The longest-surviving failure is a silent green tick. Missing receipt = `infra_error`. A loop that only emits `no_op` will trip its `progress_budget_seconds` and escalate as stalled by design.
- **PATH drift silently kills scheduled jobs.** Launchd/systemd/cron `PATH` often omits Homebrew or `~/.local/bin`. Bootstrap `PATH` at the top of tick scripts and preflight every required binary before doing work.
- **Avoid read-only bash variables.** `GROUPS=$(...)` silently fails in bash, as do `UID`, `SECONDS`, and `RANDOM`. Prefix internal variables with the loop slug.
- **Score the goal, not activity.** Scoring on PRs opened, attempts run, or messages sent optimizes busywork. Score strictly on `metric_before → metric_after` in `effects`.
- **Propose-only queues need a cap and expiry.** Unbounded proposal queues silently drive conversion to zero. Encode both a queue cap and an expiry window in `stop_rule`.
- **Detection without a finisher plateaus.** A recurring alert with no ack repeats forever. `observe_propose` loops need a finisher that records the human decision (`accepted` / `declined` / `expired`).
- **One loop, one concern.** In a multi-collector job, a single failed collector must surface as a visible warning; failing only when *all* collectors fail hides blind spots for days.
- **Verify merge gates from live API state, not summaries.** Never merge based on an agent summary or review count alone—check live unresolved non-outdated review threads at the PR's *current* head commit, and re-run the check after every push.

## Verification Checklist

- [ ] Manifest defines `goal_metric`, `effect_probe`, `finisher`, `progress_budget_seconds`, and `stop_rule`.
- [ ] Every tick emits a valid `LOOP_RECEIPT` JSON line as its final stdout line.
- [ ] Ledger and helper scripts live on durable, non-sweepable paths.
- [ ] Required binaries are preflighted on the scheduled runtime's actual `PATH`.
- [ ] Paused/retired loops keep their manifest marked retired rather than deleted so history remains auditable.
