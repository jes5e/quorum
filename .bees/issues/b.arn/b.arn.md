---
id: b.arn
type: bee
title: Port the decider skills (orchestrator-handoff/takeover/shutdown/resume) into quorum as quo-decider-*, with an agent-director reference
status: open
created_at: '2026-12-03T10:32:03.777483'
schema_version: '0.1'
reference_materials: null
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

