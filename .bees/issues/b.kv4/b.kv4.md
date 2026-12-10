---
id: b.kv4
type: bee
title: 'Decider takeover starts a project''s first decider: playbook written with the user, guidance with or without a session supervisor, README section on agent-director'
parent: null
reference_materials: null
created_at: '2026-12-09T20:06:16.935410'
status: done
schema_version: '0.1'
guid: kv4ogqw9jbdmp89fvv9kd8454fodz7x8
---

## Description

There's no way to start a project's first decider. `/quo-decider-takeover` requires `decider_playbook.md` and `decider_state.md` and stops when they're missing ("you're probably in the wrong repo directory"). Both of the operator's projects got their deciders by converting an existing decider session, so the case never came up. Asked for by the operator on 2026-12-09.

### Evidence

- **Plain sessions:** the README says to write the playbook yourself before the first takeover (`### Keeping a decider across sessions`). Nothing helps write it, and nothing says how the first decider begins.
- **Under agent-director:** the container's `decider` command, with no decider in the store, starts `<store>-decider-1` and sends it `/quo-decider-takeover` (claude-secure-container; overseer's `ad-operator-guide.md` § What `decider` does). On a new project that takeover stops on the missing files. Nothing in quorum or the container fits for this case. That's a gap between two agents, derived from the texts, not seen in a run.
- **A new feature** in the operator's sense: its design is exempt from the run bar; keep it to what the job needs.

### Wanted (operator, 2026-12-09)

1. **Takeover starts a first decider** when neither file exists.
   - It confirms with the user that this is a new decider, not a session started in the wrong folder. Keep that guard.
   - It writes the playbook **with the user, in conversation (prose, not `AskUserQuestion`)**, as `/quo-setup` now talks a new project through. The conversation covers:
     - how it answers runs' questions and what it brings to the user;
     - what it reads at startup;
     - whether a session supervisor runs its sessions;
     - the worker cap, if any;
     - what a handover check asks.
   - It writes a state file that names the decider and its repo directory. Then it carries on as a decider.
2. **The decider works with or without a supervisor.**
   - **With one,** it starts, replaces and ends sessions itself, including its successor at handoff. This already exists in takeover's standing instructions and handoff §4.
   - **Without one,** it tells the user what to do at each point the supervisor would have acted:
     - opening and naming a worker session (`/rename`);
     - what to type in it (the quorum command with `--decider "<decider name>"`);
     - at handoff, opening the successor (handoff already does this).
   - The new-decider conversation settles which case applies. It may use a sign that a supervisor started the session; that fact belongs in the supervisor's reference, not the skill.
   - Check whether takeover's standing instructions already cover the no-supervisor worker start. If they don't, add one goal sentence, not a procedure.
3. **Handoffs happen on their own.** Takeover's standing instructions already say to hand off at ~75%, read from quorum's context gauge. A new project may not have the gauge installed.
   - The first start should make sure the decider can read its own context, or tell the user how to install the gauge (`/quo-setup` offers the gauge step).
   - Without a reading, the decider tells the user it can't track its context, and hands off when they ask.
4. **The README** gains:
   - how to start a first decider;
   - a short **optional** section on running sessions under a session supervisor (agent-director): what it adds (the decider runs its workers and its own handoffs), a link, and the playbook line that names it.

   Container specifics (claude-secure-container, `decider`, stores) stay out of quorum.

### Constraints

- Fix the class: every reader of "the files are missing" and of the supervisor/no-supervisor split. That means the four decider skills, the agent-director reference, `tests/test_decider_skills.py`, the README, the SDD's decider paragraph, and CLAUDE.md's decider contract paragraph.
- Pinned contracts stay: `Takeover done`, `Handover complete`, the check question, the file names, the skill names.
- Design rules 1–3, the scratch-file convention, no tmux in the skills, no container names. Prefer what isn't Claude Code-only; the auto-memory folder stays as decided in b.arn.
- Restructure, don't append; the takeover body grows by about a paragraph at most.
- Hand edit with cold reviews under the exit rule. Checkpoint 1 is the design, with no edits, for the operator's approval.

### First run

The operator's next project: the new C++ project, or a fresh decider in an existing one, with and without agent-director.

## Closed (2026-12-09)

Merged by fast-forward from `67c8822` to `c6eba16`, after a rebase. The operator gave "ok" at Checkpoint 1 and "ok" to merge. The work was Worker 3's; its checkpoints are `~/.quorum-overseer/bkv4-checkpoint-1.md` (the design) and `-2.md`. There were four cold rounds: rounds 1–3 each had a behavior finding, and round 4 had none. Full test passes on `main` (668), run by the overseer, who also read the full diff.

**Net shipped: +202 words.** Takeover went 1,176 → 1,380, resume +2, handoff −4. README +138, SDD +50, PRD +13.

### What landed

- **First start.** Takeover's preamble: if either file is missing, ask whether this is a project's first decider or the wrong folder. In the wrong folder, stop and write nothing.
- **`## A project's first decider`.** Starting from any file already there, it writes the playbook with the user in prose. The playbook covers:
  - how runs' questions are answered and what goes to the user;
  - what the decider reads at startup;
  - the tracker and workflow;
  - the supervisor and successor naming;
  - the worker cap;
  - the handover check.

  It then writes a state file with the repo directory and the decider name, and continues from step 1.
- **Standing instructions:**
  - launch every quorum run with `--decider "<your decider name>"`;
  - "the workers are yours to run": through the supervisor when the playbook names one, otherwise tell the user what to open, name and type;
  - at takeover, check that the gauge read isn't `missing` or `stale`; if it is, hand off when the user asks, and point to `/quo-setup --configure-gauge-producer`.
- **Resume step 3** has the supervisor split in its lead. **Handoff's** missing-files stop points to takeover.
- **README:** "Starting a project's first decider" and an optional "With a session supervisor" subsection (agent-director). No container specifics.

### Declined

- supervisor detection (the conversation settles it);
- a one-file-missing clause, later covered by "either missing";
- a playbook template;
- a separate first-start check;
- `/rename` in skill text;
- live_edit's autocompact-window fact;
- test changes (no new contract strings);
- a gauge `missing` race in a freshly supervised session (predicted).

### Watch

- **The first first-start:** the operator's C++ project or a new store.
  - The conversation happens in prose.
  - Both files are written.
  - Workers get `--decider`.
  - Without a supervisor, the user is told what to open, name and type.
  - With a supervisor, a successor is named by the playbook's rule.
- **The gauge check** on deciders running without the gauge.

### Sync

Safe now: no manifest, gate or run-state change.
