---
name: issue-sweep
description: "Triage an issue backlog: close, keep or escalate"
version: 1.0.0
author: David Zhang
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [issues, triage, backlog, github, forgejo]
    related_skills: [review-swarm, fix-class-sweep]
---

# Issue Sweep

**When to use:** Sweep an issue backlog conservatively: use metadata-first triage, verify candidates against current code, and produce evidence-backed close/keep/escalate decisions.

## Overview
Use this workflow to make an issue tracker trustworthy without closing real work by mistake. It is agent- and forge-agnostic: use the repository's tracker CLI/API, current checkout, and repository policy rather than assuming a particular provider or codebase.

## When to Use
Use for an explicit backlog sweep or a recurring maintenance review. Do not use it to reprioritize product work, rewrite issue bodies, or bulk-close based on inactivity.

## Required Repository Binding
Before acting, discover or obtain: tracker target and read/write commands; close authority; incident and security close policy; live issue-marker conventions; external-contributor policy; and any failure-class registry. Default to a report or drafted comments when close authority is absent.

## Workflow
1. **Metadata first.** Fetch open issue number, title, timestamps, labels, assignees, and milestone in one bounded call. Bucket candidates as suspected fixed, stale/overtaken, duplicate, active, or recent. Do not fetch all bodies or PR diffs.
2. **Deep-read candidates only.** For a candidate, retrieve its body, linked/closing work, and material comments. Search the current tree for the symptom fingerprint and the issue identifier/marker. Inspect targeted history only when it clarifies whether the relevant area changed.
3. **Decide conservatively.**
   - Close only when current-code evidence proves it is fixed, overtaken, duplicate, or a registered failure-class instance. Attach the evidence in the closing comment.
   - Keep when a live marker refers to it, incident policy requires live verification, or the problem is still true.
   - Escalate external reports that cannot be reproduced, security-sensitive issues, and product-judgment decisions.
4. **Cross-check duplicates.** Compare duplicate candidates across batches before any action. Close the younger duplicate only when the relationship is clear and cross-link both records.
5. **Apply only authorized changes.** Post evidence comments and close issues only within the repository's authority policy. Otherwise produce ready-to-post drafts.

## Output Contract
- Closed or close-ready issues, each with current-code evidence.
- Kept issues with a one-line reason.
- Escalations with the specific unanswered question.
- Backlog shape: bucket counts, oldest still-true issue, and possible unregistered failure classes.
- Cost honesty: metadata-only versus deep-read counts.

## Common Pitfalls
- Age, inactivity, or a PR claim alone never proves an issue is fixed.
- Do not orphan a live `TODO`, lifecycle, or cleanup marker by closing its tracking issue alone.
- Do not bulk-fetch bodies or read large PR diffs when a current-tree search answers the question.
- A wrong close costs more than retaining a stale issue.

## Verification Checklist
- [ ] Every proposed close has a current-code or explicit supersession proof.
- [ ] Marker, incident, security, and external-reporter policies were checked.
- [ ] Duplicates were reconciled across review batches.
- [ ] Tracker mutations match the granted authority.
