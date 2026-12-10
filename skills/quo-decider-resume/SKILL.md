---
name: quo-decider-resume
description: For a decider session resumed after a restart, its workers stopped. Re-reads its files and brings the workers back under its current name. Pair with /quo-decider-shutdown.
---

# Decider resume

You were stopped and have just been resumed. Your conversation is back, but anything running when you stopped may not be, and your messaging name may have changed.

M = this session's memory folder (in Claude Code, the auto-memory directory the system prompt names). The files are `M/decider_playbook.md` and `M/decider_state.md`.

1. **Re-read `M/decider_playbook.md` and `M/decider_state.md` in full,** and the reference for the session supervisor the playbook names, if it has one in `<this skill's base directory>/../quo-decider-takeover/references/`. They are the truth, not your memory of them.
2. **Find what survived.** Run `ListAgents`, and, when the playbook names a session supervisor, ask it which sessions are running, paused or missing.
3. **Bring back each worker your state file lists,** in the order of the priority list, through the supervisor; without one, give the user what to open or resume and what to type:
   - **A quorum run** stopped at a clean point: start it fresh with its recorded resume command, with `--decider` set to your current name. After a restart, a run accepts a new decider name only this way.
   - **Any other worker:** resume it, so its conversation comes back, and tell it your current name.
   - Record each one's new name and supervisor id in the state file.
4. **Tell the user, in one line,** what's running again and anything that didn't come back. Then carry on with the priority list.
