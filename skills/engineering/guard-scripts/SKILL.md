---
name: guard-scripts
description: "Guard script: watcher that trips rollback or fallback"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [rollouts, guardrails, monitoring, rollback, reliability]
  related_skills: [self-improving-loops]
---

# Guard Scripts

**When to use:** Write and run a guard script—a background watcher that trips a flag rollback or fallback when a rollout goes bad. Use before arming any automated trip, rollback, cap guard, or kill-switch watcher, and whenever replacing a running one.

## Overview

A guard watches live signals after a change and reverts it on breach. A bad guard is worse than none: it rolls back healthy changes on stale data or silently stops guarding when its rollback writer fails. Every rule below comes from real production guards that failed in both directions.

## Arming

- **Wait one full lookback window of the new state before arming.** A 20-minute window that still overlaps the previous rollout step will trip on stale data.
- **Use epoch deadlines** (`date +%s` arithmetic), never `HH:MM` string compares; string comparisons break across midnight.
- **Preflight the writer** (the command that performs the rollback) at start, at breach, and on every poll: credentials resolve, the fallback/config file exists, and a dry run succeeds. A guard whose writer fails at breach time is not a guard.
- **Keep the writer, its virtualenv, and its state outside sweepable worktrees.** Automated worktree cleanup can delete a guard's environment mid-run. Use a durable run directory or the canonical checkout.

## Tripping

- **Trip only on signals the change controls.** External vendor exhaustion (e.g., a third-party provider running out of credits) should never roll back an unrelated feature flag. Keep vendor metrics as a high backstop, never the primary trip.
- **Fall back one step** (e.g., `50% → 25%`), not straight to zero unless the failure is catastrophic. The fallback must be a reviewed, dry-run-tested config file, never values typed at breach time.
- **Log every poll's readings** (timestamp, each signal, threshold, decision) so any trip—or non-trip—can be audited afterwards.

## Replacing a Running Guard

- **Never edit a running guard script in place.** The interpreter may have partially read the file. Write a new versioned file (`guard6` → `guard7`), start it, confirm it is polling, then stop the old one by its exact task ID or PID (`kill <pid>`).
- **Never use `pkill -f` or `killall`:** pattern matches kill other agents' watchers too.
- Name the armed guard and its waiter/deadline whenever you hand off or finish a turn.

## Verifying What Is Live

Read which revisions or instances actually receive traffic and at what percentage (for example, Cloud Run `status.traffic`, load-balancer weights, or ready pod digests), then inspect the config/env of *those* serving revisions—never just the desired service spec. During a traffic split (e.g., 90/10), judge the revision your change put live at its actual traffic share.
