---
name: review-swarm
description: "Audit a recent merge window with verified reviewers"
version: 1.0.0
author: David Zhang
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [code-review, audits, bugs, multi-agent]
    related_skills: [fix-class-sweep, issue-forge]
---

# Review Swarm

**When to use:** Audit a recent merge window with independent component and cross-boundary reviewers, reporting only findings verified against current code.

## Overview
Use a fresh, independent review across recently merged changes to find defects that isolated PR review and predicted CI checks miss. Reviewers inspect changes for orientation, but every verdict is made against the current repository head.

## When to Use
Use for an explicit audit or a deliberate cadence after a meaningful merge window. Do not use it as a style review, refactoring campaign, or a substitute for normal PR review.

## Required Repository Binding
Discover the merge window, merge/PR retrieval commands, component map or a defensible way to derive it, test commands, issue-publication authority, and failure-class registry. Always allocate one reviewer to cross-component and cross-PR seams.

## Workflow
1. **Gather the window.** List merged work and commits since the prior audit or an explicit date. Use diffs to locate changed behavior.
2. **Partition independently.** Assign reviewers by major component plus a cross-boundary reviewer. Give each the same live-defect brief and repository/test context.
3. **Hunt high-yield failures.** Prioritize unreachable/dead features, broken caller contracts, interactions among individually valid changes, and lifecycle/resource ownership defects.
4. **Require a failure scenario.** Every candidate must trace concrete inputs or state through current code to a wrong outcome, with current source locations. Reviewers must try to disprove it.
5. **Verify and synthesize.** Independently validate surviving candidates at head, discard already-fixed or non-reproducible reports, deduplicate, and rank by user impact. Promote repeated contract violations to a failure class rather than filing duplicates.
6. **Act within authority.** Create one concise issue per confirmed defect or produce issue-ready drafts.

## Output Contract
- Ranked confirmed findings: impact, failure scenario, current locations, introducing changes, and issue/draft link.
- Discarded candidates and the reason they failed verification.
- Failure-class handoffs, if several findings share a violated contract.

## Common Pitfalls
- Diff-reading alone is not a finding.
- Do not skip cross-boundary review; no component owner naturally owns those seams.
- Do not fix during the audit; preserve an independently reviewable finding first.
- Avoid claims from subagents until the orchestrator verifies paths, current code, and scenario.

## Verification Checklist
- [ ] Review window and component/cross-boundary coverage are explicit.
- [ ] Every finding survives verification against current head.
- [ ] Every finding contains a concrete failure scenario.
- [ ] Tracker actions respect publication authority.
