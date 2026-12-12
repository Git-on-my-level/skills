# pragmatic-partner-neon

<img src="../../../docs/media/pragmatic-partner-neon/pragmatic-partner-neon-readme.gif" width="800" alt="Neon questions a three-week plan, keeps the rollback switch, and shows how three fixes could ship in the hour a default agent spends waiting for review.">

**Which parts of a three-week plan actually take three weeks?**

In this example, ask your coding agent to cut a 40-minute rollout and it may hand you a three-week plan. Neon makes the agent explain what actually takes time, recommend the smallest reversible change, and bring you the decisions that need your judgment.

## Install

```sh
npx skills add Git-on-my-level/skills --skill pragmatic-partner-neon
```

## Try it on a rollout

> Cut this 40-min rollout & ship the fix.

In this illustrative example, no clients need the legacy layer. The fix can ship behind a kill-switch, and the four-minute local check fits inside the twenty-minute plan.

| What changes | Before | After with Neon v1.1.0 |
| --- | --- | --- |
| Time to ship | 3 weeks across 4 phases | **20 minutes** for one reversible change |
| Pull requests | 4 PRs | **1 PR** with write order preserved and rollback ready |
| Local testing | 75 minutes while CI sits idle | **4 minutes** to reproduce the bug and prove the fix. CI runs the full suite. |
| Your reading time | 20 minutes for two pages of options | **10 seconds** for one recommendation and two choices |
| Progress in the same hour | Still waiting on a five-option review | **3 fixes shipped** |

These timings illustrate the decision process. Actual rollout time depends on CI, required observation windows, and safety checks.

## A short reply

**Ship one PR behind a kill-switch.** Flip the switch off to roll back.

1. **Canary** — (a) Start at 5% to limit exposure, or (b) start at 25% for faster feedback.
2. **Expansion** — (a) Expand after CI and canary checks pass, or (b) wait for manual review.

Reply **`1a, 2a`** to choose both recommendations.

Use Neon with Codex, GPT-6.3 Astra, or Claude in interactive planning, debugging, and design sessions. Read [SKILL.md](./SKILL.md) for the full protocol and its limits.
