---
name: decision-mill
description: "Human decides or labels many items fast: decision-mill"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [human-in-the-loop, decisions, labeling, review-ui]
  related_skills: [review-swarm, issue-sweep]
  companion_repo: "https://github.com/Git-on-my-level/decision-mill"
---

# decision-mill

**When to use:** When a human needs to decide or label many items fast (feature-flag reviews, product/architecture decisions, or calibrating model outputs): set up `decision-mill`, serve cards, wait for verdicts, and read them back cleanly.

## Overview

`decision-mill` is a lightweight local web UI for churning through batches of human decisions or labels without a database—items live in plain markdown specs (spec mode) or JSONL tasks (label mode).

Canonical repository and full operating guide:

<https://github.com/Git-on-my-level/decision-mill>

Read the repository's own skill (`skills/decision-mill/SKILL.md`, plus `FORMAT.md`, `LABELS.md`, and `PLAYBOOK.md`) before authoring cards so you match the installed revision's exact schema.

## When to Use

- **More than ~10 decisions** with structured choices per item (e.g., graduate/extend/kill flags, keep/change/defer proposals).
- **Labeling or calibrating** a model or rubric against human judgment.
- Under ~10 items, ask directly in chat instead.

## Workflow

1. **Locate or clone the repo** (default `~/workspace/decision-mill`; run `git pull --ff-only` if present, then `cd tools/spec-review && npm install`).
2. **Author and validate specs/tasks:** Follow the repo's schema and run `node tools/spec-review/validate.js --locators` (spec mode) until clean. Pass `LOCATOR_ROOTS="repo=/path"` if evidence links point to a separate local checkout.
3. **Serve locally on a free port:**
   ```bash
   SPECS_DIR="<dir>" node server.js --port <port>
   ```
   Bind to `127.0.0.1` and record the PID/task ID so you stop the server cleanly once verdicts are collected. If the human reviews from a phone or another machine on a private tailnet, expose it privately (e.g., `tailscale serve --bg --https=<port> http://127.0.0.1:<port>`) and tear down the route afterwards.
4. **Hand the human one clean URL**, wait for verdicts to be recorded, read back the saved markdown/JSONL verdicts, and shut down the temporary server.

## Common Pitfalls

- Serving unvalidated specs with broken file/line locators.
- Leaving background servers or `tailscale serve` routes running after the review session ends.
- Using `decision-mill` for 2–3 quick questions that take 10 seconds in chat.

## Verification Checklist

- [ ] `validate.js` passed cleanly before sending the URL to the human.
- [ ] Every verdict was read back from disk rather than assumed from UI state.
- [ ] Temporary server (and any tailnet proxy route) was stopped cleanly after completion.
