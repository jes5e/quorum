---
id: b.3va
type: bee
title: 'quo-setup on a greenfield repo: review generated guides before the confirm gate; offer to commit what setup wrote (GitHub #11, #12)'
parent: null
reference_materials: null
created_at: '2026-12-20T17:15:27.649129'
status: done
schema_version: '0.1'
guid: 3vawfcnihkwh3trwep6yw69hgo2exwka
---

## Description

GitHub issues #11 and #12 come from a greenfield project's first `/quo-setup` (2026-12-19). Triage is in `~/.quorum-overseer/triage-setup-result.md`. #13 (no README) and #16 (no .gitignore) are included by the operator's decision (see Goal).

Operator direction (2026-12-20): fix the real greenfield issues as independently as possible, keeping quorum simple. Separately (2026-12-19): quorum should do or offer what it can, rather than leave a human to read and follow instructions.

## Goal

- **#11:** the guides setup generates get one cold review by a fresh agent before the user's confirm gate. It checks for errors, contradictions within and between the guides, and advice that doesn't fit the agreed stack. The findings come back as the reviewer's report, which is a contract between two agents. In the run, setup invented a SendMessage relay and lost about 20 minutes. Setup fixes what holds up, then asks the user to confirm. One round. This is one sentence replacing line 213's.
- **#12, finding 2:** setup's own outputs (CLAUDE.md sections, docs, and the in-repo hives including their `.hive/` markers) end up untracked. A clone re-registers hives only from committed markers, and quorum's later commits never stage the markers (b.w74's exclusion stays). At the end, setup offers to commit exactly what it wrote, naming the files, and commits only those on a yes. No `git add -A`, and never push.
- **#13 and #16 (operator decision, 2026-12-20: "Yes, readme and .gitignore for a new proj, even if they get updated"):** on a new or nearly empty repo, setup writes a starter README and a `.gitignore` suited to the agreed stack, each only where none exists. They go into the commit offer with the rest. Don't do this on someone else's project, where nothing of quorum's enters the repo.
- **No change** to `hive_commit.py`.

## Evidence

The run (operator report on #11): the generated guides held one costly error, found only because the operator asked; then 6 more defects in a forced self-review; then more from a cold reviewer. The three questions all point toward a fix (every generating setup; silent; not recovered unaided). For #12, the run left `.bees/*`, `CLAUDE.md` and `docs/` untracked, with a committed ticket inside a hive whose marker was untracked.

## Constraints

- **Size:** about +65 shipped words in `skills/quo-setup/SKILL.md`. Raise the cap with these reasons.
- **Process:** a hand edit with cold reviews under the exit rule, and `/review-quorum-changes` by a fresh agent before the checkpoint.
- **No design checkpoint:** the operator pre-authorized fixing real issues. Draft, review, then a checkpoint with the post-change report.

## Closed (2026-12-20)

Merged as a07fe3d, one squashed commit on 2a051b3. This was under the operator's pre-authorization ("as this work gets done, if you're sure it's solid, merge it"). The work was Worker 2's; its checkpoint is ~/.quorum-overseer/b3va-checkpoint-1.md. Full test passes on main (725), run by the overseer, who also read the shipped diff.

**Net shipped: +96 words** in `skills/quo-setup/SKILL.md`.

### What landed

- A fresh agent, given the agreed stack, reviews the generated guides before the confirm gate, and returns its findings as its report (#11).
- On a new or nearly empty repo, setup writes a starter README and a stack-suited `.gitignore`, each only where none exists (#13 and #16, by the operator's decision).
- If setup wrote anything into the repo, it offers to commit exactly those files, adding untracked `.hive/` markers and never tracked ones, never `git add -A`, never push (#12).
- README's setup row and SDD's setup component line were updated to match.

### Reviews

`/review-quorum-changes` ran, followed by three cold rounds (rounds 1 and 2 had behavior findings on the marker decision; round 3 was wording only).

### Watch

The next greenfield setup should show:
- the review's findings arriving as a report, not by message;
- the commit offer including the markers;
- the README and `.gitignore` written.
