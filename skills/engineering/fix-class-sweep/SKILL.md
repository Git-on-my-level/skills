---
name: fix-class-sweep
description: "Cluster repeat fixes by contract; one wholesale remedy"
version: 1.0.0
author: David Zhang
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [bugs, failure-classes, triage, architecture]
    related_skills: [subsystem-convergence, review-swarm]
---

# Fix-Class Sweep

**When to use:** Cluster recent fix work by violated contract, detect reopened failure classes, and propose one wholesale remedy instead of repeated local patches.

## Overview
Use this workflow to see repetition that individual PR review cannot: several fixes may share one violated assumption even when they span directories, languages, or symptoms. The unit of analysis is a bounded merge window, not an individual diff.

## When to Use
Use for a weekly or explicit review of recent fixes, especially in high-change repositories. Do not use it to perform ordinary PR bug review; use a merge audit for that.

## Required Repository Binding
Discover merge/PR retrieval commands, the review window, registry location/schema if present, closure observation policy, and issue-publication authority. If no registry exists, produce a proposed schema or report rather than silently creating a project convention.

## Workflow
1. **Gather recent fixes.** Retrieve merged work in the review window, including bodies and changed files where available. Include likely fix language, not only titles labeled bug.
2. **Cluster by contract.** Identify the failed assumption behind each change, independent of subsystem or symptom. Use PR bodies and current code to validate links between instances.
3. **Check closure claims.** Compare alleged closed classes with later instances. A recurrence is a reopen and requires mechanism-level analysis of why the former remedy did not prevent it.
4. **Apply a threshold.** Record small clusters; escalate repeated clusters or reopens according to repository policy.
5. **Name the wholesale remedy.** Prefer a shared primitive that makes the mistake difficult or impossible. Consider ownership consolidation next; use a ratchet/check only when prevention is impractical. Distinguish a missing primitive from poor discoverability or bypass.
6. **Record and act.** Update an authorized registry or prepare a delta. File one scoped pattern-fix issue per actioned class, not one issue per instance.

## Output Contract
- Reopened classes with prior closure and later recurrence evidence.
- New actioned clusters with members, violated contract, and proposed wholesale remedy.
- Watchlist clusters below threshold.
- Registry delta or proposed registry updates.

## Common Pitfalls
- Clustering by directory or wording hides cross-language classes.
- A PR saying “durable” does not close a class.
- Do not turn the sweep into individual PR review or an implementation epic.
- A ratchet detects recurrence after creation; do not present it as equivalent to a preventive primitive.

## Verification Checklist
- [ ] Classes are defined by violated contract, not surface symptom.
- [ ] Reopen claims identify the prior mechanism failure.
- [ ] Each actioned class has one scoped wholesale remedy.
- [ ] Registry and tracker mutations respect repository authority.
