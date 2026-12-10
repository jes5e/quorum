---
id: b.kv4
type: bee
title: 'Decider takeover starts a project''s first decider: playbook written with the user, guidance with or without a session supervisor, README section on agent-director'
status: open
created_at: '2026-12-09T20:06:16.935410'
schema_version: '0.1'
reference_materials: null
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

