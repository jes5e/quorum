---
id: b.t9j
type: bee
title: 'Fix-issue: design that moves after approval (decider rulings with no carrier, measurement-dependent multi-pass Issues, large inline relays)'
status: open
created_at: '2026-12-03T09:19:53.207589'
schema_version: '0.1'
reference_materials: null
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

