---
name: quota-burn
description: "Spend expiring model quota on zero-risk read-only work"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [quota, optimization, read-only, audits, sweeps]
  related_skills: [codebase-audit, review-swarm]
---

# Quota Burn

**When to use:** When a subscription or weekly model quota is about to reset with significant unused capacity, turn it into high-leverage, zero-risk read-only artifacts that a later owner can dispatch—without ever mutating repos, opening live PRs, or overloading hosts.

## Overview

Expiring quota is free compute if you spend it on **high-signal read-only work** (archaeology, hot-spot maps, dead-flag inventories, test-gap audits, offline benchmarks, scratch `.patch` drafts) and enforce strict safety, load, and cutoff gates.

## When to Use

- Confirmed spare quota (e.g., `< 90%` used) with enough time before reset (at least 25 minutes) on a non-sleeping workstation or worker host.
- **Never use for:** live shipping work, product-repo edits, tracker writes, merging, deploying, security publication, cold PR reviews, or anything that leaves background jobs behind.

## Safety & Resource Gates

Stop at the first failing gate:

1. **Fresh quota clock:** Verify current usage and reset time from a fresh, authoritative source (reject stale snapshots). Track one account and one reset window at a time; never copy auth files across machines.
2. **Hard stop before reset:** Do not launch new jobs at `>= 90%` used or within 25 minutes of reset. Enforce the same cutoff to terminate running burn workers cleanly (`SIGTERM` the process group, then `SIGKILL`—never `pkill -f`).
3. **Host load cap:** Check 1-minute load (`uptime`) before launching. If load is saturated (e.g., `> 2x CPU`), do not start. Cap concurrent burn jobs per host and per account (default `2–3`, hard cap `4`).
4. **Non-empty input check:** Verify prep/inventory inputs are non-empty before fanning out workers.
5. **No leftover daemons:** Store outputs in an explicit scratch/state directory (e.g., `~/.local/state/quota-burn/<run-id>/`). Never install a persistent cron, launchd job, or background loop; clean up every process this run started.

## High-ROI Work Menu

Match model tier to work type:

- **Frontier models:** Codebase archaeology, cost/latency hot-spot maps, architecture specs, offline A/B prompt benchmarks, isolated scratch `.patch` drafts with verification tests.
- **Cheaper/faster models:** Mechanical call-site inventories, dead feature-flag / unused env-var sweeps, silent-swallow (`except: pass`) maps, flaky-test inventories, doc/instruction drift audits.
- **Explicitly skip:** Unstructured file-by-file walks, cold diffs, or live PR reviews. Returning `NO_QUALIFYING_LEVER` is a valid, successful outcome.

## Execution Rules

- **Revision-explicit Git only:** Inspect code strictly via named refs (`git rev-parse`, `git grep -n -e PAT origin/main -- path`, `git show origin/main:path`, `git ls-tree -r --name-only origin/main`). No `checkout`, no working-tree edits, no dirty worktrees. Always record the exact SHA in paragraph one of every report.
- **Script first, synthesize second:** Run deterministic scripts/greps first so tokens go to analysis, not manual file scanning.
- **Checkpoint early and bound turns:** Write an initial checkpoint (SHA, method, counts) partway through, plus a wrap-up checkpoint around 80% of the turn/time budget. Do not resume expired burn runs—carry the checkpoint forward instead.
- **Scratch patches only:** If drafting `.patch` files, keep them in the burn output directory (named after the target repo) and verify them only by applying into a disposable temp tree (`git archive origin/main | tar ...`) and running scoped tests/typechecks. Never apply patches to a live checkout.
- **Private security sweeps:** For vulnerability, credential, or auth-bypass audits, isolate outputs in a `chmod 700` directory with `chmod 600` files, one directory per candidate. Report only run status (name, exit code, byte count)—never paste findings, PoCs, or excerpts into public trackers, PRs, or chat.

## Verification Checklist

- [ ] Every report is non-empty (or an explicit `NO_QUALIFYING_LEVER` skip) and records the exact Git SHA up front.
- [ ] Usage remained below the cutoff (`< 90%`, `> 25 min` before reset) or the runner terminated cleanly at the line.
- [ ] Zero repository mutations, PRs, deploys, or persistent scheduled jobs were created.
- [ ] Any security-sensitive outputs stay local under `0700`/`0600` permissions.
- [ ] All child processes started by the burn run have exited.
