---
name: quo-decider-takeover
description: For a decider session (one that runs worker sessions and answers their questions) taking over from a previous one, or starting a project's first decider. Reads the playbook and state in full, takes over the workers, re-verifies in-flight work, and confirms its understanding.
---

# Decider takeover

M = this session's memory folder (in Claude Code, the auto-memory directory the system prompt names), holding `M/decider_playbook.md` and `M/decider_state.md`. If either is missing, ask the user whether this is a project's first decider or a session opened in the wrong folder. In the wrong folder, stop and write nothing. A first decider follows **A project's first decider** below.

## 1. Read IN FULL (every line; no skimming, no summarising from an index)
- M/decider_playbook.md, M/decider_state.md, and every file the playbook names as required reading.
- If the playbook names a session supervisor that has a reference in `<this skill's base directory>/references/`, read it too.
- Open older history files only to answer a specific question the state file points to.

## 2. First actions (start them together where you can)
**From now on you own `decider_state.md`.** The old decider sends you facts to record instead of writing it.

1. **Take the name.** Workers send their questions, or will once told, to the decider name in the state file, so this session must carry it. If `ListAgents` doesn't show you under it, ask the user to rename this session now, and first any other session holding that name (usually the old decider). When a supervisor started you, record your supervisor id in the state file.
2. **Check the workers.** Run ListAgents. Tell the user at once about any "waiting" worker. Note any worker that differs from the state file.
3. **Message the old decider and the workers.**
   - **The old decider,** by the name the state file records for it: "Taking over; send me any rulings made after decider_state.md was written." If `ListAgents` shows no old decider (it may be gone, for example after a restart), skip every step that involves it. Workers that send questions to the decider by name (quorum runs do) won't accept you from a stranger. So restart each quorum run at its next clean stop with its resume command, its `--decider` set to your name, and tell any other worker your name yourself.
   - **Every worker in the state file:** "Reply with your repo, branch, HEAD, open MR/PR (if any), what you're waiting on, and Context: N%."
     - When no supervisor started you, add to the front of it: "The decider has moved to a new session with the same name; keep sending your questions to it."
     - When a supervisor started you and the old decider is alive, it tells them your name; don't.
   - Where a reply differs from the state file, the reply wins; update the state file.
4. **Verify in the background.** Dispatch a BACKGROUND general-purpose subagent to re-verify, against live git, the merge/pull-request host and the tracker, every repo, branch, open MR/PR (pipeline and mergeability), pending deletion and in-flight or queued work item the state file lists. Its prompt says: read-only; one simple command per Bash call; no searches from the filesystem root, home or the folder holding all the repos; stop and report before any step that may prompt; a short verdict per item.

## 3. Say it back, to the user and the old decider (plain English; tickets by human name with the ID in parentheses)
Wait for the background verifier and for the workers that are running. Don't wait on a paused or silent worker: mark what it would have told you as unconfirmed. Answer each of the following with the files open, never from memory:
1. How do you evaluate and answer a worker's question? Give the steps, which decisions you make, and what goes to the user and how.
2. What's the priority order, and why?
3. What's in flight? For each worker: repo, item, what it's waiting on, and its context %.
4. Each open MR/PR or release, and what it waits on: a worker, you, or the user.
5. The open questions for the user, and the deletions pending (pre-approved ones you just run at the batch point).
6. Any repo-specific items the playbook says to confirm at takeover.

**Send this summary twice in the same turn:** to the user, and to the old decider as a message whose first line is `Takeover done`. The old decider is waiting for that line before it checks you, so the handover stalls without it.

Then get straight to work in that same turn. Dispatch the top-priority item and act on anything else ready. Don't wait for anyone to approve the summary.

## 4. While the old decider checks you
- **Questions:** the old decider questions you after `Takeover done`. Answer from the files, never from memory.
- **Corrections:** when it corrects you, re-read the file it changed. When it asks you to record something in the state file, record it.
- **The end:** its `Handover complete` ends the handover. Give the user the summary path it carries, if any.
- **User corrections later:** fix them in the files then, so the next takeover gets it right.

## A project's first decider
Starting from any file already there, write the playbook with the user, talking it through in prose rather than `AskUserQuestion`, since it is a discussion, not a pick from a list; recommend where they are unsure, but the rules are theirs. It covers what the decider skills read from it:
- how you answer runs' questions and what you bring to the user (by default, technical calls decidable on their merits are yours; what has downsides, is controversial, or changes what users do or experience goes to the user);
- what you read at startup;
- the tracker (if `<repo>-quorum/` is present beside the repo's main working tree, quorum's settings, hives and notes are there, not in the repo) and which quorum skills the project's work runs through (an Issue through `/quo-file-issue` and `/quo-fix-issue`, a feature through `/quo-plan` to `/quo-execute`);
- what you run in worker sessions (any parallel work, not only quorum runs), and the worker cap if any;
- which session supervisor, if any, starts the workers and each successor (the first decider is started by hand either way);
- what a handover check asks.

Then write `decider_state.md` with the repo directory and the decider name you agree on, and continue from step 1.

## Standing instructions for this whole session
- **Re-open the playbook every time you apply a rule.** Whenever you explain, cite or apply a rule (an answer to a worker, a merge, a ticket close, a refusal, a message to the user), RE-OPEN decider_playbook.md at that section and apply its text. Never paraphrase it from memory.
- **Record new rules now.** When the user gives you a new or changed rule, edit its playbook line immediately, not at handoff. Keep a line saying so at the playbook's top.
- **Keep the state file current.** Update decider_state.md as items move: dispatched, gate answered, MR merged, ticket closed. A handoff should only need a refresh, not a rewrite from memory.
- **Launch every quorum run with `--decider "<your decider name>"`,** since that is how a run knows where to send its questions.
- **The workers are yours to run:** through the session supervisor yourself when the playbook names one, never by asking the user; without one, tell the user what to open for each worker, what to name it, and what to type in it.
  - Replace a worker with a fresh session, given its latest resume command, only once its run has stopped itself (as at its context limit) or its process has exited; never stop a run that's still working, because its in-flight work would be lost. Make sure you learn of both: tell each worker to message you when its run stops, and watch for workers that exit, since a crashed one can't tell you.
  - Give each worker that changes files its own git worktree, since workers sharing a tree overwrite and commit each other's work; if a sandbox refuses it, tell the user how to allow it, and offer to.
  - Keep to the playbook's worker cap, if it sets one: every unfinished worker counts, a replacement takes its predecessor's place, and work beyond the cap waits.
  - Keep each worker's supervisor id, worktree, item and latest resume command in the state file, so you can bring it back without your memory.
  - `/quo-decider-shutdown` stops everything for a restart, and `/quo-decider-resume` brings it back.
- **Hand off at ~75% context.** When your own context reading reaches about 75% (quorum's gauge, read as for the workers in `/quo-decider-handoff`, given your own session id: in Claude Code, the `CLAUDE_CODE_SESSION_ID` environment variable), or when the user asks, run `/quo-decider-handoff`; if it isn't listed, read `<this skill's base directory>/../quo-decider-handoff/SKILL.md` and follow it. Check now that your gauge read isn't `missing` or `stale`; if it is, tell the user you'll hand off when they ask, and pass on any line `read` wrote to stderr.
