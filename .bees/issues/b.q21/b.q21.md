---
id: b.q21
type: bee
title: 'Doc Writer: size limits are a prompt to review for bloat, never a budget to fit (raise the limit or split the page)'
parent: null
reference_materials: null
created_at: '2026-12-14T16:30:18.488764'
status: done
schema_version: '0.1'
guid: q21pngr67rdpxgf3pkgfk5zvymd5a2ic
---

## Description

Operator policy (2026-12-14): **size limits are a prompt to review for bloat, never a budget to fit.** Text its reader needs is never cut or compressed to get under a limit. When needed text goes past one, the remedy is to raise the limit, or to split the page when its size hurts reading.

### Why now

- **live_edit, 2026-12-14 (Epic t1.h3r.jq):** the Doc Writer cut three operator steps and an SDD sentence to fit the project's word and byte ceilings. Doc Review r1 passed the cuts. The end-of-run review caught them as a compromise-challenge. Evidence in `~/.quorum-scratch`: `gate-holde5-w31-ceil1.md`, `gate-holde5-w31-postcomp.md`, `doc-review-hold-e5-r1.md`, `compromises-20261214-1844-h5w31q.md`.
- **Cause:** live_edit's own doc guide ("cut equivalent text from the same page") and its gate rulings, both being fixed there. Quorum's text has no cut-to-fit language, and its customer-text test already says "omits nothing they need to act".
- **Why quorum-wide anyway:** a project's guide can carry the same flaw, and since b.otz, quorum's setup writes size limits into the engineering guides it generates. The operator chose to make this a quorum-wide rule. That's kind 4 (operator policy), so it needs no further run evidence.

### Goal

One goal sentence with its reason, where the Doc Writer reads its rules (`agents/doc-writer.md`), stating the policy and its two remedies.

### Constraints (operator, 2026-12-14)

- **Keep it simple.** State the goal and its reason; the agents work out the how. No procedure, decision table or thresholds.
- **No clauses for guessed-at failures.** Who approves a raise, how to measure, when a split is right, and what a "page" is in a given repo are the agent's and the project's to work out.
- **Fix the class, but don't add carriers.** Check whether the doc review needs anything. Its customer-text test may already cover a cut that drops needed text; if so, it gets no new text. Also check the README, the SDD, and setup's generated-guide text for a contradicting sentence.
- **Size:** about +45 shipped words at most. Less is better.
- **Process:** a hand edit with one cold review under the exit rule. The operator has approved the policy, so there's no design checkpoint: draft, review, then Checkpoint 1 with the usual post-change report.

## Closed (2026-12-14)

Merged by fast-forward from 8c6a92b to 1e9edea, with the operator's "yes". The work was Worker 1's; its checkpoint is ~/.quorum-overseer/bq21-checkpoint-1.md. One cold round; its single finding was declined on the run's evidence. Full test passes on main (668), run by the overseer, who also read the diff.

**Net shipped: +44 words** in agents/doc-writer.md (cap 1,714 -> 1,758), placed after the customer-text test: "**Size limits** prompt a review for bloat, never a budget to fit, whatever the guide says: needed text is not bloat, so it is never cut or compressed to fit; the remedy is a higher limit, or a split page when size hurts reading."

**Declined:** mirroring the sentence into the doc review. In the live_edit run, Doc Review r1 already held this position: it cut only duplicates, called the steps required, and sent the rest to the planner as a raise. Its miss there was factual, not a missing rule.

**Sync:** safe now. Every session re-reads agents/doc-writer.md.

**Watch:** the next over-limit doc in live_edit. The writer keeps needed text and asks for a raise or a split.
