---
id: b.y4y
type: bee
title: Reviewer wrappers relay file-borne design blocks verbatim; Encode accepts an open Issue as destination
status: open
created_at: '2026-12-03T15:00:42.921889'
schema_version: '0.1'
reference_materials: null
guid: y4y8cks6i6y2f53wk9ucouftzagr9kpj
---

## Description

Two small gaps found by live_edit's first `/quo-fix-issue` runs after b.t9j (planner report, 2026-12-03; manifests `run-state-quo-fix-issue-live_edit-send-path.md` and `-topocheck.md`, with gate files `gate-z8m-*`, `gate-wo7-*` and `gate-b55-*` in `~/.quorum-scratch`).

### 1. Reviewer wrappers point at the design file instead of relaying its blocks

- **What happened.** b.t9j moved fix-issue's `## Blast radius` and `## Design decisions for writers` into the per-dispatch bodies file, and left the three reviewer wrappers and the review skills unchanged, on the assumption that the wrappers still forward each block verbatim.
- **The first fresh reviewer after the change** (b.z8m test review r11) read the file. It then passed `/quo-test-writer-review` a pointer to line ranges plus the subset it judged in scope, under the right headings. The wrapped review therefore saw a filtered design.
- `agents/test-reviewer.md`, `code-reviewer.md` and `doc-reviewer.md` all say "forward … verbatim … under its same heading".
- **The planner's fix:** one dispatch-prompt line, "relay ## Blast radius and ## Design decisions for writers verbatim, not a pointer". It held in every later review (code review r36, doc review r5/r6, test review r12–r14, PM r3).
- **Three questions:** once; silent; not recovered unaided (the planner added the line).
- **Expected fix:** one sentence in each wrapper's relay bullet: a block that arrives in a file is still copied verbatim under its heading, never pointed at or cut to a subset. That gives one invocation shape for execute (inline) and fix-issue (file), and the review skills stay unchanged.

### 2. "Encode in existing ticket" lists no Issue as a destination

- Execute and fix-issue §9 (shared text, byte-identical): "destinations are a Plan Bee, Epic, Task, Subtask, or Spec Bee `t1=Doc` child".
- The Analyst's and the PM's `defer-to-existing-ticket-body: <id>` regularly name open Issues: b.fgn, b.s12 and b.yd5, with b.dm9 a candidate.
- The planner worked around it four times, through "Fix in this session — update the ticket body inline" or a new Issue.
- **Three questions:** repeated; loud; worked around. This is a gap between two agents: one names a destination the other's list doesn't allow.
- **Expected fix:** add an open Issue to the destinations, in both bodies.

### Constraints

- Restructure, don't append. Fix the class: grep every carrier of each decision (the three wrappers, the review skills' relay mentions, both §9s, the SDD, and the tests that pin either sentence).
- About +50 shipped words in total.
- The §9 edit is shared orchestrator text: mirror it byte-identically, inventory-anchored.
- One cold review under the exit rule.

