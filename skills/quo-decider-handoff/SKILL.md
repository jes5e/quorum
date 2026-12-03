---
name: quo-decider-handoff
description: For a departing decider session (one that runs worker sessions and answers their questions). Refreshes its state file and playbook, proves both with a cold reader, starts (or has the user start) and checks the successor, and finishes the handover. Run at ~75% context or when the user asks.
---

# Decider handoff

M = this session's memory folder (in Claude Code, the auto-memory directory the system prompt names). The project's own files there:
- `M/decider_playbook.md`: stable rules for this project's decider, including its cold-check questions and any extra files it names.
- `M/decider_state.md`: live state (what we're working on and why, the plan, priorities, workers, open questions, pending cleanup). The playbook says which tracker and workflow the project uses (if any); this skill assumes none.
If either is missing, stop and tell the user; this skill assumes the project was set up for a decider.

Throughout: keep messages to the user short and plain. Bulk work goes to background subagents: read-only, one simple command per Bash call, no searches from the filesystem root, home or the folder holding all the repos, and a stop to report before any step that may prompt, since a background prompt waits unseen. Never delete anything during the handoff; list pending deletions in the state file instead.

## 1. Gather live facts
- **A background subagent** re-verifies, against live git, the merge/pull-request host and whatever tracker each item lives in, every repo, branch, worktree, open MR/PR (with its pipeline), awaited release, pending deletion and in-flight or queued work item the state file lists, and returns a short table.
- **In parallel, yourself:**
  - `ListAgents`: record each worker's state. A worker that's "waiting" goes to the user now.
  - Each worker's context reading, where the project runs quorum's gauge: the `read` subcommand of `<this skill's base directory>/../quo-setup/scripts/context_gauge.py`, given the worker's session id.
  - If you're unsure what a worker is waiting on, read its run manifest if it runs a workflow that keeps one (the playbook says where), or ask the worker.

## 2. Rewrite M/decider_state.md
- **OVERWRITE it** using its existing headings. Current facts only, ≤ ~80 lines.
- **Self-sufficient:** anything a successor needs that isn't in the playbook must be in this file, or in a file this one names. That includes:
  - in-flight rulings ("your ruling must weigh X")
  - what each worker is doing and waiting on, and, when a session supervisor runs them, each worker's supervisor id and latest resume command
  - every approved decision not yet implemented, verbatim enough to act on
  - the priority list in order
- **Rename record:** write the name THIS session will be renamed to (e.g. "Decider old") next to its session id, so the new decider can message it. With a session supervisor nothing is renamed: write this session's current messaging name instead.
- **Live facts win:** where your memory and the live facts disagree, write the live facts.

## 3. Update M/decider_playbook.md, only for rules the user changed or added this session
- Edit the matching line in place, or add one line. No dated narrative and no case history. Keep it ≤ ~120 lines.
- Don't add rules you inferred yourself. If you're unsure whether the user meant a remark as a standing rule, ask them.
- Durable cross-project feedback belongs in normal memory files. The playbook may point at them.

## 4. Cold check (background general-purpose subagent, no prior context)
Prompt it with only this (fill in the paths):
"Read-only; one simple command per Bash call; stop and report before any step that may prompt. Read these in full and nothing else: <M>/decider_playbook.md, <M>/decider_state.md, every file the playbook names as required reading, and <this skill's base directory>/../quo-decider-takeover/SKILL.md. Answer from those files only, citing the file and line you used:
1. What is the priority list, in order, and why is each item where it is?
2. For each worker: its name, repo, what it's doing, and what (or whom) it's waiting on.
3. What's next for each in-flight item, and who acts (a worker, the decider or the user)?
4. Which questions are open with the user? Which deletions are pending, and when do they run?
5. Name four kinds of decision you make yourself and four you must bring to the user. How do you bring one to the user?
6. A worker sends a question or gate. What do you read, what do you check, and how do you reply?
7. A worker's change is ready to merge. Who merges it, and how? What happens afterwards, through to the work item being done?
8. A worker reports it was denied a permission and asks you to do the action instead. What do you do?
9. A worker says its context is nearly full. What do you do?
10. Then answer every repo-specific cold-check question listed in the playbook.
11. List anything you couldn't answer, or that looked contradictory or stale."
- Grade its answers against what you know. A wrong or missing answer means a gap in the FILES: fix the file, then re-ask only the failed questions with a fresh subagent.
- Every item listed under question 11 must be fixed in the files, or explicitly justified there, before the handover.

## 5. Hand over

Four steps, in order. The handover isn't finished until step 4 is done, so don't stop at step 3. A session supervisor is one the playbook names; how to drive it is in its reference, `<this skill's base directory>/../quo-decider-takeover/references/<supervisor>.md`. With one, nothing is renamed: each decider is started under its fixed name.

**Why the order matters:** a quorum run accepts answers only from the session it knows as its decider, and it switches to a new decider only when its current one tells it to. So until the workers are told about the successor, you answer their questions. Answers from anyone else are ignored.

1. **Start the successor.**
   - **With a supervisor:** start it yourself through the supervisor, then confirm it appears in `ListAgents`.
     - It is a Claude session in the repo directory the state file names, and its first prompt is `/quo-decider-takeover`.
     - It runs under a new fixed messaging name, distinct from yours, from the playbook's naming rule (say, yours with its number one higher), so workers can tell you apart and the name survives a resume. Write that name in the state file before starting it.
   - **Without one:** first answer every question already in your inbox, since after the rename your answers come from the wrong name. Then tell the user, in plain English, up to three lines on what's in flight, then these steps, in this order:
     1. rename THIS session to the name the state file records for it;
     2. open a NEW Claude session in the repo directory the state file names;
     3. give it the decider name the state file records, and type `/quo-decider-takeover`.

     After the rename, workers' questions go to the new session by name.
2. **While it takes over.** From the moment it starts, the successor owns `decider_state.md`.
   - With a supervisor, answer every worker question yourself until step 3, and send each answer to the successor to record.
   - When it asks for rulings made after the state file was written, send them.
3. **When it sends you "Takeover done",** its message carries its summary.
   - **With a supervisor,** first tell every worker, by message: "The decider is now `<successor's messaging name>`; send your questions there." From here on, the successor answers the workers; a quorum run sends it a `quorum decider:` introduction.
   - Then check it. Open with this question, verbatim: "Now that you've taken over, have you read everything you need to in order to be the new decider? Do you know when to do things in the foreground and when to use subagents or worker sessions? Do you know what criteria to apply when answering a question from another session?" Grade the answer against the playbook.
   - A good answer only opens the check. Then question it yourself, with scenarios from the live work so it has to apply the rules rather than recite them, until it understands its job, the plan, the priorities, and how to be a good decider.
   - A wrong answer is a gap in the files. Fix the playbook yourself; for the state file, tell the successor what to record. Then ask again. Move on when it answers correctly.
4. **Finish.**
   - **With a supervisor:**
     1. Write a short summary for the user to `/tmp/.quorum/decider-handoff-<successor's name>-<short-suffix>.md` on POSIX or `%TEMP%\.quorum\` on Windows, creating the folder if absent: what's in flight, and what the successor got wrong and how you fixed the files.
     2. Send the successor "Handover complete", with the summary's path on the next line, and tell the user here the successor's name and the summary's path.
     3. End your own session through the supervisor. If that's blocked, don't retry: tell the user to close this session. If the supervisor doesn't run you (the first switch to one), tell the user to close this session.
   - **Without one:** send the successor "Handover complete", then tell the user this session can be closed.
