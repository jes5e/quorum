---
id: b.t9j
type: bee
title: 'Fix-issue: design that moves after approval (decider rulings with no carrier, measurement-dependent multi-pass Issues, large inline relays)'
parent: null
reference_materials: null
created_at: '2026-12-03T09:19:53.207589'
status: done
schema_version: '0.1'
guid: t9js2xt9a5hbmi3ktrdk4ccua7oq9bdd
---

## Description

In `/quo-fix-issue`, the design kept moving after the Analyst gate approved it, and the run had no carrier for the changes. A live_edit Issue ran 42 hours of wall time and about 21 agent-hours: 105 dispatches, 41 Engineer rounds, 31 code reviews, 9 Analyst rounds and 16 gates. Quorum's rungs fired correctly (earned-chain escalation twice, premise checks twice, fresh dispatches over the bound), so the run wasn't stuck in a loop. The length came from three things. This is a diagnosis-first ticket. Checkpoint 1 is evidence only.

### Evidence (live_edit, b.z8m, 2026-12-01 → 12-03; files in `~/.quorum-scratch`)

- `run-state-quo-fix-issue-live_edit-send-path.md` (§ CURRENT, § Rounds, § Lanes), `ledger-20261201-1918-w7z8m.md`, `code-review-z8m-r{18..31}.md`, `gate-z8m-*.md`.
- live_edit's own diagnosis: `diag-z8m-loop-d3.md`. Treat it as a lead, not a finding.
- A second run for item 3: b.ykq's post-completion dispatches relayed `## Blast radius` as a summary plus a path (from W7's manifest and returns, to be located).

### 1. Decider rulings that changed the design never reached the reviewers (a gap between two agents)

- The orchestrator put figure and rule questions to the decider at gates it wrote itself, outside the skill's gates. For example, `gate-z8m-pinrule-nmin-w4.md`, `gate-z8m-pinfactor-w9.md` and `gate-z8m-occ-w9.md` ruled `n_min` three times in about 4 hours. A pin rule was added after pass 4b.
- The rulings lived only in gate files and manifest prose. §5 relays the approved proposal's `### Blast radius` "as amended by any premise-check return", and nothing carries a decider ruling into it.
- Reviewers then disputed rules that had already been ruled (code review r30 item 1, r31).
- Find: every place a ruling lived, which relay should have carried it, and which reviewer missed it. Also whether the orchestrator should have routed these questions through the Analyst (premise check, re-dispatch) instead of a hand-made gate.

### 2. A design that depends on measurements, run as a single Issue

- The proposal named several build passes (A, B1–3, F2, 4a, 4b), and figures that only a measurement settles.
- The writers were dispatched in four phases. §4 calls Phase B "the only forward-path dispatch of the writers".
- About 13 code-review rounds trace to design settled by measurement mid-build.
- b.txn put "measure before building" into breakdown and declined fix-issue on one smaller case (b.cn2: once, loud, recovered). This is the second case, and it didn't recover unaided.
- Find: whether the Analyst gate could have seen it (a proposal naming several build passes, or a design pending a measurement), and what the smallest response is: an Analyst recommendation to plan it through `/quo-plan` and `/quo-execute`, measure first, or nothing.

### 3. Large relays embedded whole in every dispatch

- §5's table relays `## Blast radius`, `## Design decisions for writers` and the Issue body "verbatim and inline, never as a file path".
- Design revisions here were 70–100 KB. Orchestrators worked around the rule under context pressure until a decider ruled it non-compliant: design by path (73 KB rev files), the Issue body as a `bees show-ticket` instruction (code review r33), and b.ykq's Blast radius as a summary plus a path.
- b.mfz moved `/quo-execute`'s ticket text to a file written per dispatch, for the same reasons: a file copied from the ticket stays verbatim; the Doc Writer has no shell; a bees pointer adds coupling.
- Find: the orchestrator-context cost of these relays per Issue, and whether a per-dispatch file fits fix-issue. The `**Proposal:**` file is overwritten by later returns, so it would need a snapshot per dispatch.

### Also, only if cheap

- The ledger's "approx" timestamps run out of order (ledger rows 80–83, 99–101). Our own pace measurements rely on ledgers.

### Declined at filing

- A separate review mode for measurement records: downstream of items 1 and 2.
- Code reviews scoped onto `/tmp` gate files: a departure; §5 already scopes reviewers to a diff or a ticket.
- Fresh Engineers below the 675k bound, the 15 h wait and the permission-prompt stall: live_edit's own choices, or agent-director.

### Constraints

- Orchestrator hand edit: inventory-anchored, mirrored with execute where the text is shared, with cold reviews under the exit rule.
- Kind 5: items 2 and 3 are earned only by what the evidence shows. Item 1 is a gap between two agents.
- Neutral: no project figures, no bees coupling.
- Checkpoint 1 is the evidence and a design per item, with no edits, for the operator's approval.

## Closed (2026-12-03)

Merged by fast-forward from `a472ec4` to `a33cf1b`, after a clean rebase. The operator's go: "ok" at Checkpoint 1, then "merge both".

**Commits:** the draft and nine cold rounds; each commit message carries its round's findings, tags and word deltas.

The work was Worker 2's. Its checkpoints are `~/.quorum-overseer/bt9j-checkpoint-1.md` (the diagnosis) and `-2.md`. Full test passes on the rebased head (636). The overseer ran Full test on the branch and read the execute and fix-issue diffs.

**Net shipped: −68 words:**
- fix-issue −73;
- execute +34;
- `agents/analyst.md` +3;
- `agents/pm.md` −22;
- the other role files −1 to −3.

Also: `ticket_bodies.py` gains an `--issue` mode with 12 new tests, and `docs/sdd.md` and the REWRITE-BRIEF §6 amendment are updated.

### What landed

- **Item 1:**
  - **Both bodies' §6:** "Operator direction that changes what the design states, at a gate or in any message, is Analyst-gate **Revise** feedback, so the Analyst checks it against the code before any role acts on it."
  - **The fold uses the same test:** "feedback that changes nothing the design states" goes into Approve.
  - **fix-issue's Revise shape** states what is on disk once anything has landed.
- **Item 2:** nothing. The operator approved the multi-pass design knowingly; the measurement was of the change itself; the cost was item 1's.
- **Item 3:**
  - **fix-issue §5 delivers by file:** every role reads a file written by `ticket_bodies.py --issue <id> --proposal <path>` just before each fresh dispatch. The file carries the Issue body, the directive (`## Authoritative design directive`), `## Blast radius`, `## Design decisions for writers`, and the rest of the proposal verbatim.
  - **Cut:** the who-gets-what sentences and two relay table rows.
  - **Role files:** they read "dispatch carries" rather than "dispatch prompt carries".
  - **`agents/analyst.md`:** asks for exact contract heading lines.
  - **The helper was probed on 433 saved proposals:** 406 carried with no lost line; 27 refused with a true one-line error, mostly deltas.
- **One goal sentence for the predicted window** (an unapproved return in the file), per the overseer, replacing a sentence reworded across rounds 3–7.

### Declined

- **Round 9 F1:** the PM no longer receives folded feedback. Folded feedback, by definition, changes nothing the design states.
- **The carrier restructure** (an unapproved return in its own file).
- **Ledger timestamps,** and execute's relays by file. No evidence for either.

### Residuals

- A delta revision with exact headings is copied without its base.
- A compaction mid-Revise discussion loses conversation-only feedback.
- The post-completion `**Proposal:** none` gap is out of scope; the helper exits 2 there, and §5 routes that to re-derivation.

### Rollout

The role files change, so:
1. Sync.
2. Reload the agents in every live_edit session.
3. Every session re-reads fix-issue, execute and the changed role files.

Retire the overseer's interim rule (relays inline) at the same time. Do it at a quiet point, letting a fix-issue run finish its current Issue first.

**Correction (2026-12-09):** the quiet point was unneeded. The new role files accept the old relay form, a session that re-reads mid-run switches at its next step, and agent files hot-reload, so the sync was safe mid-run.

### Watch: the first live_edit `/quo-fix-issue` run

- Fresh dispatches cost a path, not 30–90 KB.
- Roles act on the file's blocks.
- A decider ruling that changes the design goes through the Analyst.
- No role meets an unapproved return.
- Writers don't document or test deferred work they now see in the file.
