---
id: b.rm8
type: bee
title: 'First-decider playbook gaps from a greenfield run: authority default, worker worktrees, rules carrier, supervisor item (GitHub #15, #18-#20)'
status: open
created_at: '2026-12-20T17:15:08.228814'
schema_version: '0.1'
reference_materials: null
guid: rm8ynhc8egc6for7fh7syrcvovsthxgw
---

## Description

GitHub issues #15, #18, #19 and #20 come from a greenfield project's first decider (2026-12-19 and 12-20). Each one is a real-run gap in what `/quo-decider-takeover`'s first-decider path has the playbook cover. The triage and evidence are in `~/.quorum-overseer/triage-decider-result.md`. #21 and #22 are out of quorum's scope (agent-director or container), so they get no change here.

Operator direction (2026-12-20): fix the real greenfield issues as independently as possible, keeping quorum simple; ask only about real decisions.

## Goal

The fixes, each one goal sentence or a restructured clause, mostly in takeover's first-decider checklist (line 48) and its standing instructions:
- **#15:** a recommended default for the decider's own decision authority (the operator's words from the run), and successor naming dropped from the checklist (handoff's default covers it; README:233 follows).
- **#18:** each worker that changes files gets its own git worktree (a standing instruction), and the playbook covers what worker sessions are for.
- **#19:** the playbook carries, at its top, that rules the user gives go into it at once.
- **#20:** the supervisor item asks what starts the workers and successors, noting that a first decider is started by hand either way.

## Constraints

- **Size:** about +90 shipped words. Reword the one checklist sentence rather than appending clauses.
- **Pins:** `tests/test_decider_skills.py` pins stay. Caps move with reasons.
- **Process:** a hand edit with cold reviews under the exit rule, and `/review-quorum-changes` by a fresh agent before Checkpoint 1.
- **No design checkpoint:** the operator pre-authorized fixing real issues. Draft, review, then a checkpoint with the post-change report.

