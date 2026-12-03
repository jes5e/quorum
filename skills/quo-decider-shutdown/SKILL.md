---
name: quo-decider-shutdown
description: For a decider session about to be stopped for a restart. Brings every worker to a clean stop, records each, pauses supervisor-run workers, and says when it is safe. Pair with /quo-decider-resume.
---

# Decider shutdown

The user is about to stop everything: this session, the workers, and possibly the machine they run on. Your job is to make sure nothing is lost. When they come back, `/quo-decider-resume` must be able to pick up every worker from your files alone.

M = this session's memory folder (in Claude Code, the auto-memory directory the system prompt names). The files are `M/decider_playbook.md` and `M/decider_state.md`.

1. **Bring each worker to a clean stop.** Tell each worker to stop at the next point it can resume from without loss:
   - **A quorum run:** its next unit boundary (a finished Task or Issue), after deferral hygiene.
   - **Other work:** a point where everything worth keeping is committed or written down.

   Ask each to reply to you by message once it has stopped, with its resume command. You can't see its screen. Record what each one says.
2. **Record each worker in `M/decider_state.md`:**
   - its supervisor id;
   - its worktree;
   - its item;
   - its latest resume command;
   - whether its tree is committed.

   Refresh the rest of the state file from live facts, as `/quo-decider-handoff` step 2 does.
3. **Pause every worker the session supervisor runs,** so its conversation is kept (the supervisor's reference, in `<this skill's base directory>/../quo-decider-takeover/references/`, says how). Tell the user which other sessions to close.
4. **Tell the user, in one line:** "Safe to shut down", plus anything that isn't clean (a worker that couldn't reach a clean stop, a dirty tree). Then stop. Don't pause yourself: the user stops this session, and `/quo-decider-resume` brings you back.
