---
id: b.rm8
type: bee
title: 'First-decider playbook gaps from a greenfield run: authority default, worker worktrees, rules carrier, supervisor item, tmux names (GitHub #15, #18-#21)'
parent: null
reference_materials: null
created_at: '2026-12-20T17:15:08.228814'
status: done
schema_version: '0.1'
guid: rm8ynhc8egc6for7fh7syrcvovsthxgw
---

## Description

GitHub issues #15, #18, #19 and #20 come from a greenfield project's first decider (2026-12-19 and 12-20). Each one is a real-run gap in what `/quo-decider-takeover`'s first-decider path has the playbook cover. The triage and evidence are in `~/.quorum-overseer/triage-decider-result.md`. #21 was added later (see Goal); #22 is out of quorum's scope.

Operator direction (2026-12-20): fix the real greenfield issues as independently as possible, keeping quorum simple; ask only about real decisions.

## Goal

The fixes, each one goal sentence or a restructured clause, mostly in takeover's first-decider checklist (line 48) and its standing instructions:
- **#15:** a recommended default for the decider's own decision authority (the operator's words from the run), and successor naming dropped from the checklist (handoff's default covers it; README:233 follows).
- **#18:** each worker that changes files gets its own git worktree (a standing instruction), and the playbook covers what worker sessions are for.
- **#19:** reword takeover's existing "Record new rules now" standing instruction so the decider also keeps a line at the playbook's top saying to record rules at once. This uses no separate checklist item, so it reaches successors on older playbooks too, and the rule keeps one home.
- **#20:** the supervisor item asks what starts the workers and successors, noting that a first decider is started by hand either way.
- **#21 (added 2026-12-20, overseer's verdict reversed):** in `references/agent-director.md` **First prompt and names**, give the tmux session name the same value as the messaging name (`--tmux-session-name`), so the operator can find and attach to every session by its name.
  - **Evidence:** the qp project's decider ran outside claude-secure-container and followed quorum's reference exactly, which gave every session agent-director's default `<cwd>-<id>`. The operator couldn't tell sessions apart and wrote a ~120-line attach helper.
  - **Why quorum:** inside the container, the `sandbox-decider` skill already prescribes the matching names, so quorum's reference is the only carrier outside it.
  - **Size:** about +20 words.
  - **Out of scope:** #22, the attach helper, stays out.

## Not changed, with reasons

- handoff step 1's state-file list and the §6 isolation gate in execute and fix-issue (#18 points 2 and 4): once each worker gets its own worktree, no run failed on either;
- `delegated-gates.md` (#15's suggestion): a decider applies its playbook, and no run showed a conflict.

**#18 under the sandbox (revisited 2026-12-20):** the reporting project ran on the operator's own Mac, where Claude Code's Bash sandbox is on, and the issue records `git worktree add` failing there (`.git/worktrees` is read-only). That's a real failure on the one machine where this arose. By the operator's standing direction for refused writes (b.fnp: stop, say how to allow it, or offer to fix it with the user's approval), the worktree instruction carries the same: where the sandbox refuses it, tell the user how to allow it, or offer to. Keep it to one clause. Check that sdd:1060 still holds when README:233 changes.

## Constraints

- **Size:** about +90 shipped words. Reword the one checklist sentence rather than appending clauses.
- **Pins:** `tests/test_decider_skills.py` pins stay. Caps move with reasons.
- **Process:** a hand edit with cold reviews under the exit rule, and `/review-quorum-changes` by a fresh agent before Checkpoint 1.
- **No design checkpoint:** the operator pre-authorized fixing real issues. Draft, review, then a checkpoint with the post-change report.

## Closed (2026-12-20)

Merged as b72bdb5, one squashed commit on a86de7d. This was under the operator's pre-authorization ("as this work gets done, if you're sure it's solid, merge it"). The work was Worker 4's; its checkpoint is ~/.quorum-overseer/brm8-checkpoint-1.md. Full test passes on main (725), run by the overseer, who also read the shipped diff.

**Net shipped: +112 words.** Takeover +97, agent-director reference +19, handoff −4.

### What landed

The first-decider checklist is now a list. It covers:
- the default for decision authority (#15);
- what worker sessions run (#18);
- which supervisor starts the workers and each successor (#20).

Successor naming left the checklist, and handoff's default covers it. Each worker that changes files gets its own worktree; if the sandbox refuses it, the decider says how to allow it and offers to (#18). "Record new rules now" keeps a line at the playbook's top (#19). The tmux session name matches the messaging name (#21). The README followed.

### Reviews

`/review-quorum-changes` found nothing that must change. Two cold rounds followed, both wording only, and the lane closed.

### Watch

The next first decider should show:
- the authority default recommended;
- worktrees per worker;
- the playbook's top line;
- the supervisor recorded for successors;
- tmux names matching the messaging names.
