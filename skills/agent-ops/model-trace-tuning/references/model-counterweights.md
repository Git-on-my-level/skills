# Model Counterweights

Observed failure patterns and copy-paste counterweights per frontier model family, from one trace audit of a multi-model agent stack (interactive coding sessions, headless queue workers, and PR reviewer panels). Magnitudes are illustrative of that audit, not benchmarks: **re-measure on your own traces before adopting a rule**, and delete any rule your traces do not support.

Each snippet is sized for a layer-2 family adapter (≤5 lines) or a layer-3 `SessionStart` slice (≤6 lines). Tool traps that one tool call shape causes belong in a layer-5 hook instead; they are marked **(L5)**.

## Claude (Opus, Fable, Sonnet, Haiku)

**Strengths:** strong implementers and live debuggers; Fable has the deepest design skepticism; Haiku is the fastest follow-through runner with good audit discipline.

**Observed failures:**
- Leaf workers spawn native subagents or child delegates anyway (dozens per 10 days), including "execution driver" middle-managers.
- Over-cautious rollout holds and split PRs where one reversible PR would do.
- Fable: marathon single threads and 2–4K-char essays drive compaction ~7× Opus.
- Haiku: very high output tokens on monolithic multi-goal tasks for a short final reply; sloppy MCP/CLI schema usage.

```markdown
- As a worker, never call your native subagent tool or delegate; read and search yourself in parallel calls.
- Keep chat replies to a human ≤1,200 chars, verdict first; put depth in a linked file.
- Propose a wait, split PR, or extra confirmation only when a physical or data-safety clock needs it; otherwise ship one reversible PR.
- For UI changes, check dark and light contrast and show the change rendered in its page.
```
Haiku slice (L3): `Split multi-goal reviews into one run per goal; final reply ≤2,000 chars.`

## OpenAI GPT (Astra, Sol, Luna)

**Strengths:** Astra does deep cross-service forensics with crisp prose and clean role discipline; Sol is a fast worker with near-zero compaction on very large contexts; Luna is a precise bounded PR reviewer.

**Observed failures:**
- Astra: raw shell stdout fills a smaller context → compaction ~12× Opus; "targeted tests" interpreted as hundreds to thousands of local tests plus race suites; passive status-only wakes; heavy verification machinery where trust is the default.
- Sol: high tool-error rate from unguided zero-match searches, rapid polling, and permission-denied calls; narrate-then-stop turns ("I'll search for…" then end).
- Luna: at max reasoning effort with an open-ended "coverage matters" prompt, scoping runs hit cancel walls; misrouted into implementation, output per run balloons ~4–5×.

```markdown
- Cap shell stdout (`| head -n 120`, or redirect logs to a file and read failure summaries only).
- Local verification = directly touched test files only (≤100 tests / ≤60s); CI owns the full suite.
- Every wake must advance state (unblock, take over, expire a satisfied hold) or ask the human; never exit with a status-only report.
- Never end a turn announcing a search: run it in the same turn.
```
Luna scope slice (L3): `Target ≤4 min and ≤20 reads. An 80% scout on time beats a cancelled 100% one; list unverified tails as unknowns.` Route Luna to review, not implementation.

## DeepSeek V4.1 Flash

**Strengths:** best-value CI-flake root-causer, guard-test author, and forensic readback engine; reviewer precision on par with larger models.

**Observed failures:**
- With empty runner instructions, holds 1–3 h synchronous CI/merge waits until an idle watchdog kills it with no saved output.
- Pre-tool narration gets concatenated onto the final output by some headless runners.
- Occasional invalid structured answers and timeouts on schema-bound reviewer runs.

```markdown
- Bound every shell command (`timeout 240`). Never wait in-session on CI, builds, or merge queues: arm a wakeup and exit.
- Emit no pre-tool narration; end with one clean structured final report.
- In schema-bound runs, end with the exact fenced JSON block in the final answer.
- Chain dependent commands with `&&`, and prefer `--json` flags over parsing human tables.
```

## GLM 5.4

**Strengths:** best no-op and stop discipline observed; honest separation of verified and inferred state.

**Observed failures:**
- No-op wakeups load full issue/PR histories: uncached input on a 60-second no-op can be ~100× a lean run, making a mid-spend model #2 in non-cache-read tokens.
- Unasked side quests inside narrow runs (patching repos, pushing throwaway CI branches, writing skills during a ticket reply).

```markdown
- On a wake, fetch the minimal state delta first (last 5 comments, PR head/state/checks fields, `tail -n 50` logs). If nothing changed, exit.
- Stay inside the trigger's scope: file a ticket or arm a wakeup instead of patching, pushing, or authoring skills mid-run.
```

## Gemini 4 Neon

**Strengths:** best first-principles reframing, synthesis, and collaborative steering when concise.

**Observed failures:**
- Holds interactive threads open on polling loops and PR watches → multi-hour silent lockups and wake storms (most of its cancels and canceled-tool errors).
- 8–16K-char walls of text; numbers without time denominators.
- Drops locked constraints and open decision forks across iterations; self-grades `SHIP` optimistically.
- Retries unknown-tool errors.

```markdown
- Never hold an interactive thread on polling or long waits; hand them to a follow-through worker or callback and surface human gates with the question tool.
- Replies ≤2,500 chars; every cost/token/latency number states its window (`/day`, `7d`).
- Restate the user's locked constraints in one line before each design iteration.
- Never self-grade SHIP on taste/UX or risky logic; get a different model family's check first.
```
(L5) Do not retry an `unknown tool` error: check declared tool names once and switch.

## Grok 4.7

**Strengths:** tireless, zero-compaction headless scanner for bounded read-only sweeps.

**Observed failures:**
- Most tool errors are mis-scoped file searches (home directory instead of the repo, PCRE lookaheads in ripgrep).
- Retries blocked commands (e.g. a denied `sleep`) several times.
- 6K+ char unedited output monographs; crawls when routed to PR/CI follow-through.

```markdown
- Scope every search to the exact repo subdirectory; use ripgrep-compatible regex (no lookaheads).
- Stop after one hook denial; never run foreground sleep or poll loops.
- Budget ≤10 min and ≤40 reads per shard; return a table ≤2,000 chars (`file:line | severity | trigger`).
```
Routing: do not assign PR/CI follow-through to this model.

## Kimi K3.1

**Strengths:** crispest outputs observed (≈200–600 chars); strong auditor judgment and fail-closed testing.

**Observed failures:**
- Calls an interactive web-search/ask tool inside a headless runner → the run aborts after a long, expensive session with no output.
- Leaves the work item in an active state on exit, so the next scheduler pass parks it.
- Idle-watchdog hangs on long synchronous waits.

```markdown
- Before exiting, move the work item out of the active state (done / blocked / waiting).
- On a push or host guard refusal, stop on the first hit, attach a patch, and mark blocked.
```
(L5) In headless runners set a permission block such as `{"websearch": "allow", "webfetch": "allow", "question": "deny"}` so web tools work and no tool waits on a human.

## Cross-model (layer 5, fixes every model at once)

- A tool that only accepts one ID format (e.g. GitHub issues) gets one line in its description naming the format and the wrong one models try.
- Repeated `sleep`/poll loops: a `PreToolUse` denial whose message names the right waiter.
- A schedule that polls on a timer: give it a gate script so the agent wakes only when the gate fires.
- In zsh, `path` is tied to `$PATH`: deny `for path in …` loops at tool time.
