---
name: codebase-audit
description: "Whole-codebase structural audit, not diff review"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  hermes:
    tags: [codebase-audit, architecture, technical-debt, software-development]
    related_skills: [review-swarm, fix-class-sweep, subsystem-convergence]
---

# Codebase Audit — finding the forces, not the smells

**When to use:** Use when auditing a whole codebase structurally: strategic, leverage-ranked findings about systemic forces, not diff review, bug debugging, or style smells.

## What this skill produces

A single tracking document with ~8–12 named issues, each a *class* of problem
with file:line evidence, a "why it matters" tied to this repo's velocity, a
mechanical prescription, and open questions — capped by one synthesis issue
(the meta-force behind the others) and a priority table ranked by leverage.

The unit of finding is a **force or structure**, never an instance. "This
function is too long" is not a finding. "Every incident produces a prose rule
and nothing ever converts rules into checks" is a finding — it explains a
hundred instances and predicts the next hundred.

## The mindset (read this before running anything)

1. **You are auditing the derivative, not the position.** The question is
   never "is this code good?" — it's "what does this structure do to the cost
   of the *next* thousand changes?" A 5,000-line file matters because it makes
   every future edit to that domain expensive and risky, not because it's ugly.

2. **Every prose rule is a scar.** Documented conventions (AGENTS.md,
   CLAUDE.md, style guides) exist because something went wrong once and the
   architecture couldn't prevent a recurrence. The agent/contributor docs are
   therefore your best map of where the architecture doesn't enforce itself.
   Read them as a list of *unenforced invariants*, each one a compensating
   control for a missing mechanical boundary.

3. **Look for asymmetric forces.** Healthy systems have forces in both
   directions: things get added AND things get deleted; flags get created AND
   sunset; versions ship AND retire. For each accretion pattern you find, ask
   "what force closes this loop?" If the answer is "none", you've found a
   compounding cost. The synthesis issue of the whole audit is usually of this
   shape.

4. **Locally rational, globally expensive.** Don't hunt for mistakes. Most
   structural debt is a sequence of individually correct decisions
   (compatibility shims, rollout flags, one more wrapper) whose *sum* nobody
   chose. Framing findings this way keeps the audit credible and non-blaming —
   and points at process fixes instead of people fixes.

5. **Velocity sets the stakes.** A convention held by reading comprehension is
   fine at 10 commits/month and doomed at 4,000/month with agent authors.
   Measure the commit regime first (Phase 1) because it converts "nice to
   have" findings into "this is probabilistically failing right now."

6. **Respect what's good.** Explicitly name the repo's genuine strengths and
   mark them as worth protecting. An audit that reads as pure criticism gets
   ignored; one that shows judgment about what works earns trust for its
   negative claims.

## Phase 0 — Read the self-description before the code

Read, in order: the root agent/contributor docs (AGENTS.md, CLAUDE.md,
CONTRIBUTING), README, architecture docs (`docs/`, ADRs, `docs/epics/` or
equivalent normative design docs), and any per-component guides.

Extract two lists as you read:

- **Claims** — every statement of intent or invariant ("X is the single
  source of truth", "service A never does Y", "exactly one canonical
  collection", layering diagrams). These are *hypotheses to test* in Phase 2.
- **Rules** — every "never/always/must" aimed at contributors. For each, note
  whether anything mechanical enforces it (lint, CI gate, type system, code
  structure) or only reading comprehension does.

Do not skip this phase to "look at real code first." The doc-vs-reality gap is
the single richest source of high-level findings, and you can only see the gap
if you know what was claimed.

## Phase 1 — Cheap structural census (numbers before reading)

Spend 20–30 minutes collecting numbers *before* reading implementation code.
These calibrate everything and become the audit's "Context numbers" section —
they let a reader (and you) judge severity instead of taking vibes on faith.

Collect:

- **Commit regime**: commits in the last month; fraction of messages matching
  `fix|revert` (a rough churn/rework proxy); who the top authors are (humans?
  agents? — agent-heavy repos need mechanical enforcement far more urgently).
- **Largest handwritten files** per language, excluding generated/vendored.
- **Counts of anything that accretes**: routers/endpoints, util modules,
  feature flags / env constants, API version prefixes, migration-related
  modules, TODO/FIXME markers, doc sizes.
- **Repo composition**: how much of the checkout is product code vs generated
  vs vendored vs local artifacts (du by top-level dir).

Probe cookbook (adapt names; always sanity-check the first output):

```bash
# Commit regime
git log --since="1 month ago" --format=%s | wc -l
git log --since="1 month ago" --format=%s | grep -icE 'fix|revert'
git shortlog -sn --since="1 month ago" | head

# Largest handwritten files — MUST exclude noise dirs or the result is garbage
fd -e py -e swift -e dart -e rs -e ts . \
  --exclude venv --exclude node_modules --exclude build --exclude .build \
  --exclude target -x wc -l | sort -rn | head -20
# then also filter generated suffixes (.g.dart, l10n, protobuf output, …)

# Accretion counts (examples — adapt to the stack)
grep -rhoE '"/v[0-9]+' backend/routers/*.py | sort | uniq -c | sort -rn
ls backend/routers | wc -l
grep -rcE '^[A-Z_]+_ENABLED|os\.getenv' backend/utils/config* | head
```

Two hard-won rules about probes:

- **Your first probe result will be wrong.** Vendored deps, venvs, and
  generated files will dominate any naive size/count scan. Fix the excludes —
  and notice that the noise itself is usually a finding ("authoritative code
  is buried in non-authoritative material; every search and every agent
  context pays for it").
- **Every number you publish must be reproducible by a stated method.** If a
  number surprises you, re-derive it a second way before trusting it.

## Phase 2 — Test the claims against the code

Now do *targeted* reads — you are verifying hypotheses from Phase 0, not
reading the codebase linearly.

- **For each claim, find the counterexample.** If the docs say "X is the
  single source of truth", enumerate every place that actually holds
  authoritative state. If a normative doc says "exactly one canonical
  collection, legacy only during rollout", open the service that implements it
  and read its imports — a "canonical service" that also imports the legacy
  store, rollout guards, and compatibility projections is a migration frozen
  mid-flight.
- **Check whether the rulebook violates itself.** Grep the main entry points
  for the exact patterns the docs forbid (e.g. docs forbid bare
  `asyncio.create_task()` → grep `main.py` for it). One self-violation is
  worth a page of argument: it proves the rule is unenforceable as prose.
- **Count the copies.** For each core domain concept (the 3–5 nouns the
  product is about), count independent implementations and hand-maintained
  model declarations across services and clients. N hand-written copies with
  no generated contract = every change costs N× and drifts silently.
- **Trace one critical path end-to-end** (the flow the product exists for)
  and ask of each hop: what happens when the peer is down? Is completion
  durable or does it depend on a live connection / an in-memory buffer?
  Fragility on the *central* artifact outranks fragility anywhere else.
- **Read the test suite's table of contents.** Test file names tell you
  whether coverage maps to promised behavior or to past incidents
  (`test_lock_bypass_fixes.py` vs `test_conversation_locking.py`). Check how
  tests are discovered — an opt-in list means passing tests can silently
  never run.
- **Look for abandoned re-layerings**: a `services/` dir with one subpackage,
  a half-adopted pattern, a "new way" used by 10% of call sites. A
  half-migrated layer is worse than none, and it reveals that migrations here
  don't finish — feed that to the synthesis.

Keep a running evidence file: every observation with `path:line`, plus the
command that produced each number.

## Phase 3 — Step back and synthesize

This is the step most audits skip, and it's where the value is. With 15–25
raw observations, stop collecting and ask:

1. **Cluster into classes.** Merge observations that are the same force
   wearing different clothes. Aim for 8–12 issues; if you have 30, you're
   still listing instances.
2. **Find the meta-issue.** Ask: *what single process property, if changed,
   would have prevented most of these?* Lay the issues side by side as
   `trigger → response` pairs (incident → prose rule; migration → flag; new
   need → new wrapper; iteration → new version prefix) and look for the
   missing arrow — usually some form of "nothing ever deletes / closes /
   converts." Write this as its own issue; it's the audit's thesis.
3. **Name each issue as a claim, not a topic.** "Architecture lives in prose
   more than code" and "Source of truth is plural" are theses someone can
   agree or disagree with. "Backend issues" is not.
4. **Assign severity by exposure**, not by ugliness: (how many future changes
   pay this cost) × (how bad is failure). A production-deadlock-by-convention
   outranks any amount of dead code.

## Phase 4 — Prescriptions: mechanical, incremental, native

Every issue gets a prescription. Rules for writing ones that get adopted:

- **Mechanical over exhortative.** Never prescribe "be careful" or "document
  better." Prescribe the lint, the CI gate, the manifest with required
  fields, the generated contract, the wrapper type that makes the wrong thing
  unrepresentable. Test: could a new agent violate this prescription without
  a red X? If yes, it's not mechanical yet.
- **Copy patterns the repo already has.** Before prescribing new
  infrastructure, find where the repo already solved a similar problem and
  say "mirror that" (e.g. "make finalization a durable job — the repo already
  runs Cloud Tasks queues for sync jobs; copy that pattern"). This halves the
  perceived cost and proves feasibility.
- **Prefer inverting a seam over rewriting a system.** "Move pool selection
  inside the database layer so callers can't get it wrong" beats "migrate to
  async SDKs everywhere." When a big decision genuinely is needed, present
  2–3 coherent end states and say which is the cheapest incremental step —
  don't pick the rewrite by default.
- **Process prescriptions for process problems.** If the meta-issue is
  "nothing converts rules into checks," the fix is a standing rule
  ("postmortems may not end with only a doc edit") and a cadence (scheduled
  flag sunsets, deprecation lanes), not a one-time cleanup.
- **Every compatibility seam gets an exit.** Any prescription that adds a
  flag, adapter, or parallel path must include sunset criteria, an owner, and
  a kill date — otherwise you're prescribing the disease.

Then build the **priority table**: one row per action, columns for issues
addressed, effort (low/medium/high), and leverage. Sort by leverage-per-
effort. Cheap decisions (write the sunset plan, write the authority matrix)
often outrank expensive code work — say so.

## Evidence discipline (non-negotiable)

- Every factual claim carries a `path:line` reference, verified against the
  working tree on the audit date; footer lists the sources checked.
- Separate observation from interpretation. "`shared.dart:203` returns null
  on request failure" is observation; "callers see absence, not failure" is
  interpretation; keep the seam visible.
- Include an **Open questions** line per issue for what you couldn't
  determine (usage data, intent, ownership). This marks the audit's limits
  and gives the owner an obvious next step — it builds trust rather than
  spending it.
- If feasible, run **two independent passes** (fresh agent or fresh session,
  no shared notes) and fold the results. Convergent findings are strong;
  single-pass-only findings deserve extra verification. Record the method in
  the doc header.

## Output format

A single markdown tracking doc:

1. **Header**: date, scope, method, status legend (🔴 open / 🟡 partial /
   🟢 resolved) — it's a living doc, not a one-shot report.
2. **Context numbers**: the Phase 1 census, so severity is judgeable.
3. **Issues 1..N**, each: thesis-as-title with status emoji → **The
   problem** (2–4 sentences) → **Concrete evidence** (bulleted, file:line)
   → **Why it matters** (tied to velocity/exposure) → **Prescription**
   (numbered, mechanical) → **Open questions**.
4. **The meta-issue last**, synthesizing the others, ending with a one-
   sentence prescription for the whole audit.
5. **Priority table**: action × issues addressed × effort × leverage.

## Anti-patterns

- **Instance listing** — 40 findings of the form "file X is too long."
  Cluster or cut.
- **Style-guide energy** — naming nits, formatting, minor duplication. Wrong
  altitude for this skill.
- **Rewrite prescriptions** — "migrate to microservices/async/new framework"
  as a first recommendation. Prescribe the seam inversion instead.
- **Unverified vibes** — any number or claim you can't back with a command or
  a file:line. Cut it or verify it.
- **Severity flattening** — presenting "never use purple" and "this
  convention causes production deadlocks" at the same level. (Noticing that
  the *repo* flattens severity this way is, itself, a finding.)
- **Pure criticism** — failing to name what the repo does unusually well and
  flagging it as worth protecting.
- **Advice without an owner or exit** — prescriptions that add process/flags
  with no sunset are the meta-issue recursing into your own audit.
