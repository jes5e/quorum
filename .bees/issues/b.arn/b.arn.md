---
id: b.arn
type: bee
title: Port the decider skills (orchestrator-handoff/takeover/shutdown/resume) into quorum as quo-decider-*, with an agent-director reference
parent: null
reference_materials: null
created_at: '2026-12-03T10:32:03.777483'
status: done
schema_version: '0.1'
guid: arnxkrf7gqx9fc4bn38rizi9e5r8m361
---

## Description

Port the four decider skills into quorum. Today they live unversioned in the operator's `~/.claude/skills/orchestrator-{handoff,takeover,shutdown,resume}`, edited by hand with ad-hoc backups. live_edit keeps its own forked copies (`.claude/skills/decider-*`).

They are the other half of a contract quorum already owns. Quorum runs take `--decider`, send `quorum decider:` introductions, and accept answers only from their current decider. The decider skills tell runs a successor's name, and restart runs fresh under a new name after a restart. Two homes for one contract has already cost double edits (2026-12-01/02: the replace-and-cap rule and fixed names, made in both copies, with live_edit's left on a side branch).

### Decisions already made by the operator (2026-12-03)

- **Names:** `quo-decider-handoff`, `quo-decider-takeover`, `quo-decider-shutdown`, `quo-decider-resume`. The role stays "decider"; "overseer", "leader" and "planner" were declined because "decider" is already the contract word (`--decider`, `**Decider:**`, `quorum decider:`) and "planner" collides with `/quo-plan`.
- **Messages:** "Takeover done" and "Handover complete", with no trailing period, pinned by a test.
- **The handover check:** the fixed wording, where a good answer to the opening question only opens the check, then scenarios from the live work. Not live_edit's "interrogate it as best you can".
- **Supervisor-neutral skills:** the skills say what to do ("with a supervisor, do X through it"). How, for agent-director, goes in a short orientation reference beside them (`references/agent-director.md`), read when the playbook names agent-director as the session supervisor. It holds only what agent-director's help doesn't make obvious, each fact deleted once upstream help carries it:
  - the first prompt goes after `--`;
  - `--name` gives a fixed messaging name;
  - replace with `spawn --instance-id … --reuse-finished`;
  - `pause` only works on a waiting row;
  - ending your own session means TaskStop on background tasks, then `kill` on your own instance;
  - ListAgents names come from the folder unless `--name` is given.
- **Container specifics stay in claude-secure-container,** in its own skill: the wrapper, `--ad` and `$SANDBOX_AD_STORE`, `<store>-decider-<n>` and the `decider` command, `cpu-slot`, iTerm2, and folder rules. The Agent Director session agreed on 2026-12-03, and its `./setup` links quorum's skills automatically.
- **live_edit retires its copies** after the port. Its specifics move into its playbook: required reading, the merge-queue checks, cold-check questions, the watcher, and the post-compaction hook check. It renames `planner_state.md` to `decider_state.md`.

### Sources

- The canonical skills: `~/.claude/skills/orchestrator-*/SKILL.md`. Backups and history are in `~/.quorum-overseer/backup-orchestrator-*`.
- live_edit's forks (read only): `/Users/jesseg/code/nvidia/ov/live_edit/.claude/skills/decider-*`.
- The deciders' guide, whose generic facts go to the reference: `~/.quorum-scratch/report-container-agent-director.md`.
- Evidence behind the rules:
  - `~/.quorum-scratch/ad-pilot-log-notifications.md`, `ad-pilot-log-live-edit.md`;
  - `decider-handoff-notifications-{1,2}.md`;
  - `~/.quorum-overseer/overseer-state.md` UPDATE sections on the notifications pilot (2026-11-10) and `## Now`.

### Constraints

- **Quorum's design rules apply in full:**
  - any stack;
  - shell snippets paired POSIX and PowerShell;
  - project-neutral, with no machine paths, no container names and no tmux in the skills;
  - the scratch-file convention;
  - goals, not procedures.
- **Readers outside quorum change in the same plan:**
  - claude-secure-container's `decider` command, which sends `/orchestrator-takeover` and `/orchestrator-resume` (or a repo's `/decider-*`) by name;
  - each project's playbook, which names the skills;
  - the operator's `~/.claude/skills/orchestrator-*`, to be removed after the switch.
- **Weigh Claude Code lock-in:** the playbook and state files live in Claude Code's auto-memory folder, and messaging uses SendMessage and ListAgents. State what is kept and why; the file-only channel stays parked (memory `project_codex_readiness_backlog`).
- **Process:** a new feature's contracts are exempt from the run-evidence bar. Any rule beyond the existing skills' text needs evidence. A hand-edit batch with cold reviews; Checkpoint 1 is the design, with no edits.

## Closed (2026-12-03)

Merged by fast-forward from `a33cf1b` (b.t9j) to `33fb3cd`, after a clean rebase. The operator's go: "go" at Checkpoint 1, with the SDD and PRD paragraphs, then "merge both".

The work was Worker 3's. Its checkpoints are `~/.quorum-overseer/barn-checkpoint-1.md` (the design) and `-2.md`. There were three cold rounds; round 3 was wording only, and the lane closed. Full test passes on `main` (668), run by the overseer, who also read the four skills, the reference, the test, and the README, SDD and PRD diffs.

**Shipped:** 3,464 words new to quorum, against 3,465 in the four `~/.claude/skills/orchestrator-*` skills they replace:
- handoff 1,523;
- takeover 1,176;
- shutdown 300;
- resume 263;
- `quo-decider-takeover/references/agent-director.md` 202.

`tests/test_decider_skills.py` pins:
- the skill names, with no `orchestrator-` left;
- `Takeover done` and `Handover complete`, with no period;
- the check question, verbatim;
- `decider_playbook.md` and `decider_state.md` in all four skills;
- `--decider`;
- every bundled path.

CLAUDE.md (by the overseer, on `main`, with the operator's approval after a re-review) gains:
- the repo-layout bullet;
- 14 → 18 skills;
- a contract paragraph.

Its cap goes 4,750 → 4,836, which also covers the `ticket_bodies.py` line for b.t9j.

### What landed

- **The ports themselves:** the four skills come in as `quo-decider-*` and use only "decider".
- **Neutrality:** no tmux, store or container names, and no machine paths. The name check is "does ListAgents show you under the state file's decider name".
- **The supervisor reference:** each skill says what to do with a session supervisor; how to do it with agent-director is in the reference. That covers the first prompt after `--`, `--name`, `--reuse-finished` replacement, `pause` only on `waiting`, and self-end (TaskStop, then `kill` with `AGENT_DIRECTOR_INSTANCE_ID`).
- **The 75% trigger** reads the decider's own context from quorum's gauge helper.
- **Workers' gauges** are read through the helper too, not through a hard-coded `/tmp` path.
- **The handoff summary** goes to `decider-handoff-<successor's name>-<suffix>.md`. Its path rides on `Handover complete`, and the user is told the path in both sessions.
- **Two review fixes:** the successor's name must be distinct from the old decider's, and it is written as "the decider name".
- **live_edit's specifics** go to its playbook: required reading, merge-queue checks, cold-check questions, the watcher, and state-file rules. The full map is in Checkpoint 1 §4.

### Declined

- "plus any checks the playbook adds";
- a takeover hook for playbook steps;
- a pause-timeout fact;
- pinning "Safe to shut down";
- resuming a quorum run with its conversation instead of a fresh restart.

### Rollout (in order)

1. Host: links for the four `quo-decider-*` skills in `~/.claude/skills`.
2. Containers: sync or rebuild. Safe mid-run, since it only adds files.
3. claude-secure-container (Agent Director):
   - `decider` sends `/quo-decider-takeover` and `/quo-decider-resume`;
   - the container skill takes over the container specifics;
   - the guide points to quorum's reference.
4. The notifications playbook: the new skill names, plus the supervisor line and its successor naming rule.
5. live_edit:
   - its playbook gains the §4 items;
   - `planner_state.md` is renamed to `decider_state.md`;
   - its `.claude/skills/decider-*` are deleted.
6. Remove `~/.claude/skills/orchestrator-*`, after every running decider has taken over under the new skills.
7. Update `ad-operator-guide.md`.

### Watch

- A decider finds its own session id for the gauge; the port dropped "from the scratchpad path".
- The first self-handoff under the new skills: the successor's fixed name, the summary path relayed, and the self-end through the reference.
