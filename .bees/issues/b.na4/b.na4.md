---
id: b.na4
type: bee
title: Decider skills name where a session finds its own session id for the gauge (CLAUDE_CODE_SESSION_ID)
status: open
created_at: '2026-12-09T21:28:44.923127'
schema_version: '0.1'
reference_materials: null
guid: na4cgvpdg9jy4n74cn7d5q1jse4qt1u9
---

## Description

The decider skills read the decider's own context from quorum's gauge but never say where a session finds its own session id.

- `/quo-decider-takeover`'s standing instructions say to hand off at ~75% "(quorum's gauge, read as for the workers in `/quo-decider-handoff`)". Handoff reads a worker's gauge "given the worker's session id".
- The three orchestrators already name the id's source in their context guards: `CLAUDE_CODE_SESSION_ID` (quo-execute L281, quo-fix-issue L288, quo-breakdown-epic L163). The decider skills don't.

### Evidence

- **2026-12-09, Worker 2 (b.cvf Checkpoint 1):** it couldn't read its own gauge. Nothing in its context showed its id: not the environment block, and `ListAgents` gives only a short ref. The gauge directory held six files from concurrent sessions. Workers 1 and 3 found the variable; Worker 2 didn't. Fixed for workers in the overseer's `WORKER.md`.
- **b.arn's watch item:** "a decider finds its own session id for the gauge; the port dropped 'from the scratchpad path'". Both real playbooks pass the id from the environment by hand (b.kv4 round 4's note).
- **b.kv4 (`c6eba16`) made the miss mislead.** Takeover now checks at once that the gauge read isn't `missing` or `stale`, and if it is, tells the user to install the gauge. A decider that can't find its own id reads `missing`, so it tells the user to install a gauge they already have, and then hands off only on request.
- **Three questions:**
  - how often: one session of three, on this machine;
  - announces itself: partly (the decider says `missing`, but blames the wrong cause);
  - recovered unaided: no.
- **Scope:** every quorum user who runs a decider, since the gap is in the shipped skills, not in this repo.

### Goal

One fact where takeover's ~75% bullet reads the gauge: the decider's own session id is in the `CLAUDE_CODE_SESSION_ID` environment variable. State it as the orchestrators' guards do, or as a stated goal (design rule 2: no bash-only snippet). About +12 words.

### Constraints

- Fix the class: every place a decider skill reads its own context (takeover, handoff, resume, shutdown). Name the variable once if one place serves.
- It names a Claude Code variable, as the orchestrators already do. No new coupling beyond theirs.
- One cold review under the exit rule.

