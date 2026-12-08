---
name: page
description: "Page the human's phone: done, failed, blocked, urgent"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [notifications, paging, alerts, human-in-the-loop]
  related_skills: [guard-scripts, self-improving-loops]
  companion_repo: "https://github.com/Git-on-my-level/agent-pager"
---

# Page a Human

**When to use:** Reach the human on their phone with the `page` CLI (`agent-pager`) when work finishes or fails while they may be away, when you are blocked on a decision only they can make, or when something is urgent enough to wake them.

## Overview

`page` sends a push notification to the human's phone via configured backends (Bark, ntfy, etc.). A `wake` alert rings through mute and Do Not Disturb, so it interrupts sleep and meetings—use it strictly for genuine emergencies.

Canonical repository: <https://github.com/Git-on-my-level/agent-pager>

Run `page status` first if you are unsure whether it is configured (exits `1` if no backend is active). If `page` is missing or unconfigured, note that in your report and continue—never call a push API directly or invent a custom sender.

## Choose the Severity

Page only when the human would want to know now and may not be watching. Never page about routine progress or anything visible in the active chat.

**`info`** — normal notification (long task finished/failed while away, or a non-urgent blocked decision):

```bash
page --dedupe "train-42" --source rollout --url "<link>" "Train 42 failed at eligibility, nothing deployed"
```

**`wake`** — rings through DND. Use **only** when one of these is true:

- The coordinating agent has died or failed over.
- Production has tripped, rolled back, or is actively harming users with no automatic recovery.
- User data is at risk unless a human intervenes soon.
- A blocked action requires human approval and waiting will cause real harm.

When unsure whether an event qualifies for `wake`, use `info`.

```bash
page --sev wake --dedupe "lead-down" --source failover --url "<link>" "Lead silent 15 min, takeover started"
```

## Write the Message

- **Lead with the actionable fact** in one short line: `Backend rollback at 5%, T2 tripped`, not `Update on deployment`.
- **Always pass `--dedupe`** with a stable event key (e.g., `lead-down`) without timestamps or counters so multiple agents reporting the same incident collapse cleanly.
- **Pass `--url`** linking straight to the PR, issue, or dashboard with full detail.
- **Keep sensitive data out.** Messages traverse third-party push servers and appear on lock screens—never include secrets, tokens, user IDs, email addresses, or private content.

## Read the Result

| Exit | Meaning | What to do |
| --- | --- | --- |
| `0`, `sent` | Backend accepted it | Report it as sent, not as seen |
| `0`, `suppressed` | Duplicate key inside dedupe window | Do nothing; never alter the key to bypass dedupe |
| `0`, `capped, did not ring` | Over hourly wake cap; downgraded to `info` | Note in your report that it did not ring |
| `0`, `may not have rung` | Ringing backend failed; fallback accepted | Note it may not have rung and use another channel if urgent |
| `1` | All backends failed or unconfigured | Report and fall back to another channel |
| `2` | Bad CLI usage | Fix the command flags |

`sent` does not mean the human saw it, and a page never grants approval. Keep respecting guarded-action boundaries and continue safe parallel work.

## Testing

`page test --sev wake` verifies the route without ringing. Use `page test --sev wake --loud` only when explicitly asked by the human, as it actually rings.
