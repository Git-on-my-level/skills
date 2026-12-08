---
name: issue-forge
description: "Write prescriptive, code-grounded engineering issues"
version: 1.0.0
author: David Zhang
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [issues, planning, code-review, grounding]
    related_skills: [issue-sweep, subsystem-convergence]
---

# Issue Forge

**When to use:** Create prescriptive engineering issues through draft, independent code-grounding review, owner-filtered revision, and evidence-backed publication.

## Overview
Use this workflow when an issue prescribes code-level changes such as modules, APIs, ownership boundaries, or enforcement mechanisms. It separates the author from an independent code-reading critic so plausible but false implementation claims are corrected before publication.

## When to Use
Use for substantial pattern-fix or design issues. Skip it for short symptom reports, obvious local guards, and issues that do not make code-level prescriptions.

## Required Repository Binding
Discover the repository root, draft location, issue-creation command, target paths to inspect, and any design/failure-class conventions. Obtain the owner's appetite: intended outcome, acceptable behavior change, and scope boundary.

## Workflow
1. **Set the frame.** For a re-attempt, identify the mechanism that made the earlier closure claim false. Record the owner's appetite before designing a prescription.
2. **Draft cheaply.** Write a reusable local draft. Mark each code-level claim as observed from source or inferred from broader evidence. Do not polish yet.
3. **Run an independent grounding pass.** Assign a separate reviewer/agent to read named files and call sites before critiquing. Ask it to verify factual claims, API fit, enforcement reality, migration blast radius, and unaddressed failure modes. Require each finding to state: what is wrong, why it matters, and a concrete text correction. Explicitly exclude scope/appetite recommendations unless requested.
4. **Fold by channel.** Accept factual corrections by default. Filter judgment and appetite suggestions through the owner's stated frame; narrow claims or name a follow-up rather than silently changing the agreed scope.
5. **State complements.** Every claim that something is enforced, guaranteed, or impossible must name what the mechanism proves, what it cannot prove, and what covers that gap.
6. **Publish deliberately.** Remove draft annotations, include evidence, proof obligations, cut list, and sizing honesty. Create the issue only when the repository's publication authority permits it.

## Output Contract
- A grounded issue or publication-ready draft.
- Evidence, a single coherent prescription, explicit scope/cut list, and named proofs.
- A fold report listing accepted corrections and rejected recommendations with reasons.

## Common Pitfalls
- Polishing before source grounding wastes effort.
- Citations do not compensate for a claim that was never verified.
- Do not let a critic silently redefine owner-approved scope.
- Do not use this costly loop for a simple symptom issue.

## Verification Checklist
- [ ] An independent reviewer read relevant current source.
- [ ] Every code-level assertion is supported or removed.
- [ ] Enforcement claims include their limits and gap coverage.
- [ ] Publication respects the owner's appetite and tracker authority.
