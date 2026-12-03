---
id: b.x8q
type: bee
title: 'Breakdown: a measure Task''s decision goes into the build Tasks'' body text, not as a revision (matches execute)'
parent: null
reference_materials: null
created_at: '2026-12-03T10:26:55.798158'
status: done
schema_version: '0.1'
guid: x8qr3voyfymiwoyktw45wr4z41n2reqp
---

## Description

The breakdown's measure-first sentence and `/quo-execute`'s Approve rule disagree, in practice, on where a decision for another Task lives. A live_edit breakdown drafted `## Design revision (Analyst)` placeholders into its build Tasks for the measure Task to fill. When one of those build Tasks later had its own Analyst Approve, the ticket ended up holding two revisions under one heading.

### Evidence (live_edit, Epic 6; from `~/.quorum-overseer/sweep-1.md` §3, files in `~/.quorum-scratch`)

- **The draft planted the shape.** `draft-breakdown-f9p-e6-7a24.md:58` (also `:87`, `:185`, `:737`) reads: "the orchestrator of Task 1 writes the decision under `## Design revision (Analyst)` in Task 7's and Task 8's bodies, replacing the placeholders there". That follows live_edit's own Task 5m model (`run-state-quo-breakdown-epic-b.f9p.pre-e6-w8-7a24.md:31`).
- **Execute's rule says the opposite** (`skills/quo-execute/SKILL.md` §6, Approve): "Write what it decides for another Task into that Task's body text, not as a revision."
- **The result:** Task 7 (`t2.f9p.pg.i5`) holds two revisions. Its own Approve was recorded "beside Task 1's existing memory revision, which it does not replace" (`gate-e6chain-t7-analyst-r4n6.md:11`). Approves at b.hh6, b.3d5 and b.rwg also wrote decisions for other Tasks as revisions.
- **Three questions:**
  - how often: it piled up once, from a cause that appeared in 4 Approves across 2 Epics;
  - announces itself: half;
  - recovered unaided: no.
- **A gap between two agents:** the breakdown's "writes the decision into their bodies" doesn't say what execute requires, body text and not a revision.

### Goal

Breakdown §6's measure-first clause says the decision goes into the build Tasks' body text, not as a revision, in execute's own words, so the two skills can't be read differently. A few words. Check every other carrier of the decision (breakdown's PM prompt, `docs/sdd.md`'s measure-first line, tests) and fix the class in one pass.

### Constraints

- A hand edit on a branch, with one cold review under the exit rule.
- Expected size: about +5 words.
- No change to execute.

## Closed (2026-12-03)

Merged by fast-forward from `639943c` to `ec8ba8c`, with the operator's "yes" to the fix and "merge".

**Commits:**
- `cde9b8a`: the draft;
- `ec8ba8c`: cold round 1, wording only (0 words).

The work was Worker 1's, from its own sweep finding (`~/.quorum-overseer/sweep-1.md` §3). Its checkpoint is `~/.quorum-overseer/bx8q-checkpoint-1.md`. Full test passes on `main` (620), run by the overseer, who also read the full diff.

**Net shipped: +7 words** in `skills/quo-breakdown-epic/SKILL.md` (cap 3,198 → 3,205). `docs/sdd.md` gains the same words, plus the reason, which isn't capped.

### What landed

Breakdown §6's measure-first clause now ends: "…as a Task of its own that writes the decision into their body text, not under `## Design revision (Analyst)`". It names the heading, not "a revision", for two reasons: the breakdown skill never mentions revisions, and the heading is the string live_edit's draft planted and the string execute and the role files key on. `/quo-execute`'s Approve rule was unchanged.

### Declined

A contract-surface pin of the heading on the breakdown. It guards a predicted rename, not a failure any run has shown.

### Sync

Safe mid-run. A breakdown that already drafted placeholders keeps them; only the next draft is affected. live_edit was told separately to move Epic 6 Task 7's second revision into body text.

### Watch

The next breakdown with a measure Task writes its decision into the build Tasks' body text, with no revision placeholder.
