---
id: b.9iu
type: bee
title: 'Fix-issue: an Analyst proposal missing its contract headings never reaches the gate (delta revisions)'
parent: null
reference_materials: null
created_at: '2026-12-15T21:33:08.683482'
status: done
schema_version: '0.1'
guid: 9iup34wvbb9uxvfnuec1pjzkrwsmodiu
---

## Description

In `/quo-fix-issue`, an Analyst revision came back as a delta: only the changed ruling, leaning on the previous revision for everything else. It nearly reached the writers.

### Evidence (live_edit, 2026-12-15, `/quo-fix-issue b.54d`; files in `~/.quorum-scratch`)

- Analyst dispatch #5 (revision 3, triggered by an Engineer's second design question) returned `proposal-b.54d-p3vz-r3-delta.md`. It is 32 KB and has only `### Recommended approach`, `### Decisions for writers`, `### Blast radius`, `### Policy decisions this change implies`, a non-contract `### Runs and decision rules`, and `### Deferred refinements`. It has no `### Problem`, `### Root cause`, `### Why` or `### Alternatives considered`. It relied on revision 2 (`proposal-b.54d-p3vz-r2-approved.md`).
- **The orchestrator offered it as fine.** The recommended option at `gate-b.54d-analyst-r3-p3vz.md` said: "The directive becomes revision 2 … with revision 3 … superseding it where they differ."
- **The decider caught it by eye** and answered Revise, form only. Dispatch #6 returned the whole revision. Cost: one extra Analyst dispatch, about 10 minutes and 250k tokens (`ledger-20261215-0017-p3vz.md`).
- **The rule exists in prose and failed.** `agents/analyst.md` says: "Return the revision as a whole Design Proposal, restating what stands from any earlier proposal rather than referring to it".
- **The helper didn't refuse it.** `ticket_bodies.py --issue … --proposal` refuses a proposal only when one of the three relayed sections is missing (`PROPOSAL_BLOCKS`). This delta had all three, so it would have been carried, and the roles would have read revision 3's changes alone. b.t9j listed this exact residual: "A delta revision with exact headings is copied without its base."

### Three questions

- **How often:** deltas recur. b.t9j's probe found 27 of 433 saved proposals refused, mostly deltas, though those lacked a relayed section. This is the first delta seen with every relayed heading.
- **Announces itself:** no. It was silent through the helper and through the orchestrator's own gate recommendation.
- **Recovered unaided:** no. The decider caught it.

### Goal (kind 3: a structural guard where prose has already failed)

A proposal missing the Analyst's contract headings never reaches the Analyst gate. When the Analyst's return is checked and found incomplete, the orchestrator sends it back as a form-only Revise naming what's missing, then runs the gate on the whole revision.

- Most likely shape: widen the helper's existing check to the contract's required headings, and have it run on the Analyst's return before the gate. Fix-issue §5 already routes "one it cannot carry" to a Revise; that sentence may only need to say when the check runs.
- Decide which contract headings are required in every proposal and which are conditional (for example `### Upstream-fetch status`, or `### Options the body did not consider`), from `agents/analyst.md`'s own contract, not by guessing.
- A premise-check return (labels plus Blast radius entries, no full proposal) and other non-proposal returns must still pass. Name every Analyst return shape and how the check treats each.

### Constraints

- Add no new wording to the Analyst's role file. That prose already exists and failed, which is why this is a structural guard.
- **Fix the class:** list every carrier of "the proposal is whole" and "when the helper refuses" (fix-issue §3 and §5, the Analyst gate, execute's escalation path if it shares the helper, `analyst.md`, the helper and its tests, the SDD), and give the decision one home.
- An orchestrator body changes, so the inventory-anchored process applies: REWRITE-BRIEF §5 and §6 go in the reviewer dispatch. Cold reviews under the exit rule.
- Probe the widened check on the saved proposals in `~/.quorum-scratch`, as b.t9j did. Count how many whole proposals it would wrongly refuse. That number must be zero, or each case explained.
- Checkpoint 1 is the design plus the probe, with no edits, for the operator's approval.

## Closed (2026-12-15)

Merged by fast-forward from f407b66 to 76f1913, after a rebase, with the operator's "yes" at Checkpoint 1 and to merge. The work was Worker 2's; its checkpoints are ~/.quorum-overseer/b9iu-checkpoint-1.md (the design and probe) and -2.md. Three cold rounds: rounds 1 and 2 each had one behavior finding on when **Proposal:** is recorded, now recorded in the manifest write that opens the gate; round 3 was wording only. Full test passes on main (680), run by the overseer, who also read the full diff.

**Net shipped: +9 words** (fix-issue +16, execute -7; analyst.md unchanged).

### What landed

- **ticket_bodies.py** requires every contract heading except ### Upstream-fetch status (conditional on reference_materials). PROPOSAL_BLOCKS lost its required flag.
- **fix-issue §5:** the helper runs on each Analyst return as soon as §6 writes it. A return it cannot carry goes back to the Analyst before any gate, by the Revise shape, with the helper's line and that return's path as the feedback.
- **Both bodies, §6 (Tier 2):** each Analyst return is written to a new scratch file, and its path is recorded on **Proposal:** in the gate-opening manifest write. A refused delta therefore never overwrites the revision it leans on.
- SDD and REWRITE-BRIEF §6 amended; b.t9j's residual ("a delta revision with exact headings is copied without its base") is closed.

### Probe

On 763 saved proposals, the drafted helper refuses 62: the existing 53 plus 9 new, five of them real deltas. It wrongly refuses no whole proposal with exact headings.

### Declined

- execute's check: no delta since b.rgw's whole-revision rule;
- the verdict-trailer and Upstream-fetch checks;
- new Analyst wording;
- the round-reviewer predictions listed in Checkpoint 2.

### Watch

The first live_edit fix-issue run with an Analyst revision: does the orchestrator run the check on the return before the gate?

### Sync

Safe mid-run. Every session re-reads fix-issue and execute.
