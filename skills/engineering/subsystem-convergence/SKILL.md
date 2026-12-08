---
name: subsystem-convergence
description: "Converge a repeatedly failing subsystem to one owner"
version: 1.0.0
author: David Zhang
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [architecture, ownership, state-management, bugs]
    related_skills: [fix-class-sweep, issue-forge]
---

# Subsystem Convergence

**When to use:** Converge a repeatedly failing subsystem by inventorying contested-state mutations, assigning one owner, and proving the ownership contract behaviorally.

## Overview
Use this when a subsystem is receiving symptom-by-symptom fixes for the same contested state. The objective is not another guard: it is one authoritative mutator, complete migration of mutation sites, and a behavioral proof of the resulting contract.

## When to Use
Trigger when two or more related fixes land in a short window, a prior durability/convergence claim reopens, or a proposed change introduces reconciliation flags, observers, or booleans to synchronize two owners. Do not use for an isolated bug without a repeated-state-management pattern.

## Required Repository Binding
Discover recent relevant changes, subsystem paths, language/process boundaries, test command, and any design-note or failure-class registry conventions. For re-attempts, read the prior closure claim and its follow-up evidence.

## Workflow
1. **Diagnose the mechanism.** For a re-attempt, explain what property of the former design permitted recurrence; do not merely restate the remaining symptom.
2. **Name contested state.** Write one precise sentence describing the fact whose authority is disputed.
3. **Inventory all mutations.** Search every write path across languages and process boundaries, including timers, observers, error handling, teardown, and indirect transitions. Preserve the file-and-location inventory.
4. **Choose one owner.** Give one component sole mutation authority. Convert all other components into requesters through its API or read-only projections. Delete state that can independently disagree with the owner.
5. **Write the contract first.** State owner, legal transitions, and allowed non-owner behavior in a short design note before implementation.
6. **Migrate atomically when split authority would persist.** Every former mutation site must be deleted or route through the owner. Avoid staged changes that retain two mutators.
7. **Test through a real seam.** Drive legal transitions and prove illegal mutation paths are rejected or impossible. If the owner cannot be tested, create the smallest real injection/interaction seam; source-text checks alone are only tripwires.
8. **Close by outcome.** Use the repository's observation window before declaring the class closed; merging is evidence, not proof of durable convergence.

## Output Contract
- Contested-state definition and complete mutation inventory.
- Ownership contract/design note.
- A cohesive implementation plan or PR with behavioral contract coverage.
- A recorded observation/closure criterion.

## Common Pitfalls
- A reconciliation flag is usually split authority in disguise.
- Inventorying only known call sites recreates the same bug later.
- Separate PRs are unsafe when the transition itself preserves competing mutators.
- Do not label a source-scrape assertion as behavioral coverage.

## Verification Checklist
- [ ] Every mutation site is accounted for in the implementation.
- [ ] Exactly one component has mutation authority.
- [ ] Legal and illegal transitions are exercised through a real seam.
- [ ] Closure uses observed behavior under the repository's stated rule.
