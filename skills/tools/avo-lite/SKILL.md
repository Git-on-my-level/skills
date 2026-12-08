---
name: avo-lite
description: "Evaluator-gated unattended improvement loops (AVO-lite)"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [autonomous, optimization, evaluation, lineage, stagnation]
  related_skills: [self-improving-loops]
  companion_repo: "https://github.com/Git-on-my-level/avo-lite"
---

# AVO-lite

**When to use:** Unattended, evaluator-driven improvement loops with a hard correctness gate, scored lineage, and mechanical stagnation handling. Not for one-shot work or tasks without a repeatable mechanical scorer.

## Overview

AVO-lite is a lightweight, harness-agnostic scaffold (bash + git + jq) for autonomous self-improving loops (distilled from Agentic Variation Operators). Its canonical repository and full operating guide live at:

<https://github.com/Git-on-my-level/avo-lite>

## Use Boundary

Use AVO-lite only when candidates can be evaluated repeatedly and mechanically. The scorer must separate a **hard correctness result** from the **quality objective**—never substitute model judgment for the hard gate.

Before starting an unattended run, preserve these five invariants:

1. Candidate work happens outside the canonical checkout, and only accepted work enters its lineage.
2. Every accept, reject, verification result, and infrastructure error remains in the evidence ledger and is retrieved into later iterations.
3. A candidate that fails correctness never wins on its objective score.
4. Stagnation is detected mechanically; an expensive supervisor redirects only occasionally.
5. The loop never receives implicit authority to push, publish, deploy, or alter credentials.

## Dependency and Discovery

Prefer an existing `avo` command:

```bash
command -v avo
avo --help
```

If it is unavailable, report `dependency_unavailable` and point the user to the canonical repository rather than cloning or executing remote code unasked. When installation is authorized, use `HEAD` on `main` and follow that revision's `README.md` and `SKILL.md`.

## Verification Checklist

- [ ] Scorer separates hard correctness pass/fail from the continuous quality objective.
- [ ] Candidate edits run in an isolated worktree/copy outside the main checkout.
- [ ] Evidence ledger persists across iterations on a durable path.
- [ ] Push, publish, deploy, and credential mutations remain outside the loop's authority.
