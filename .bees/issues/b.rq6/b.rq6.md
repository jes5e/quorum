---
id: b.rq6
type: bee
title: 'agent-director reference: from 0.19, pass --delivery typed on every Claude spawn, reuse and resume; drop the per-verb-help note'
parent: null
reference_materials: null
created_at: '2026-12-15T23:11:36.469098'
status: done
schema_version: '0.1'
guid: rq6qu2p6oovkhcv8tpy4zzgpa3kkedh6
---

## Description

agent-director 0.19 (0.19.1 is now Latest) requires `--delivery busy_send|typed` on every Claude spawn, finished-id reuse and resume. It has no default: without the flag, `ErrDeliveryMissing` and nothing launches. Rows created before 0.19 need it on every resume too. Per-verb `--help` is fixed upstream (#53). Source: the Agent Director session, from the v0.19.1 docs (`caller-contract.md`, `cli-reference.md`), 2026-12-12; not yet tested in a sandbox.

**Which mode, and why:** `typed`.
- Under `busy_send`, a keyed message to a covered (busy) agent is refused when it starts with `/` (`ErrCantSend`, `agent_command`). A resume step that sends `/quo-decider-resume`, or a run's resume command, by key would fail.
- A first prompt after `--` runs as a normal turn in both modes, so a slash-command first prompt still works.
- `typed` behaves like 0.18.8, with stricter readiness and submission guards.
- The container's `decider` command will use `typed` too.

**Operator go:** "ok", 2026-12-15.

### Goal

In `skills/quo-decider-takeover/references/agent-director.md`:
- **Add one version-conditioned orientation fact:** from agent-director 0.19, pass `--delivery typed` on every Claude spawn, reuse and resume, rows from before 0.19 included; not `busy_send`, which refuses keyed sends starting with `/`.
- **Delete the now-stale "per-verb `--help` lists none yet"** (#53 fixed).

Because the fact is conditioned on the version, a decider still on 0.18.8 skips it, so this merges before the operator's planned restart.

### Constraints

- Orientation only: the facts the help doesn't settle (the mode choice and its reason). No recipe beyond what the existing bullets already spell out.
- Check `tests/test_decider_skills.py` (it pins every bundled path) and the reference's cap.
- About +30 words. One cold review under the exit rule. No design checkpoint (operator approved): draft, review, then Checkpoint 1 with the usual post-change report.

## Closed (2026-12-16)

Merged by fast-forward from 62025f7 to 6a3a7b4, with the operator's "yes" (relayed by Quorum Overseer 9, who accepted Checkpoint 1). The work was Worker 1's. One cold round: one wording/procedure finding (a header pointer to per-verb `--help` with no version attached), applied by cutting it. Role-plays (a) a 0.19 successor spawn, (b) a 0.18.8 decider, (c) a 0.19 resume of a pre-0.19 row all traced correct. Full test passes on main (680), run by the overseer (Quorum Overseer 10), who also read the diff.

**Net shipped: +29 words** in `skills/quo-decider-takeover/references/agent-director.md` (cap 262 -> 291).

**Sync:** safe now. The fact is conditioned on the version, so a decider still on 0.18.8 skips it; no manifest, gate or run-state change. Every decider session re-reads the reference.

**Watch:** the first spawn, reuse and resume after the 0.19 upgrade: every one carries `--delivery typed`, and a resume sent by key starting with `/` goes through.
