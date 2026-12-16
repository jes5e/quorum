---
id: b.eg8
type: bee
title: 'Run quorum on someone else''s repo leaving no trace (only the code changes): investigate, first target agent-director'
parent: null
reference_materials: null
created_at: '2026-12-15T21:43:26.502683'
status: done
schema_version: '0.1'
guid: eg8iqum76bbciqxffqnaeadsuri6s1a8
---

## Description

The operator wants to work with quorum on someone else's project that doesn't use quorum, leaving no quorum artifacts in that repo: no bees hives, no PRD/SDD or guides, no CLAUDE.md changes, and no ticket IDs in its history. Only the code changes should land. The first project is **agent-director** (`github.com/gabemahoney/agent-director`).

This is an investigation first: what quorum touches in a target repo today, and the simplest way to run it leaving no trace. Operator go, 2026-12-15.

### What is known

- **Hives can already live outside the repo.** `/quo-setup`'s "sibling-to-repo" strategy puts them at `<parent>/<repo>-issues|plans|specs` ("right when hives should be gitignored or stay per-machine"). `hive_commit.py` skips out-of-repo hives.
- **Not designed for, untested:**
  - the required `## Documentation Locations` and `## Build Commands` sections in the target's CLAUDE.md (a tracked file in many repos);
  - doc locations pointing outside the repo (writers edit them; close-out commits stage `## Files changed`);
  - commit subjects carrying ticket IDs;
  - setup's generated guides and the guard Issue it files;
  - anything else the investigation finds.
- **`.git/info/exclude`** hides untracked files locally without touching the tracked `.gitignore`. It does nothing for edits to tracked files.
- **agent-director itself uses bees** (its maintainers track work as bees Ideas and Bugs), so its repo may already carry its own hives. Quorum's hives must not mix with or disturb them.
- The project may have its own CLAUDE.md or AGENTS.md, contribution rules and commit format, which quorum's commits would need to follow.

### Questions for the investigation

1. **Inventory.** Every file quorum writes or edits in a target repo, and every commit it makes there, by skill, from setup through execute, fix-issue, file-issue and plan.
2. **For each item:** does it already work outside the repo, or can it with configuration only (setup choices, `.git/info/exclude`)? Or does it need a quorum change? Prefer configuration.
3. **CLAUDE.md:** where can quorum's contract sections live without editing a tracked file? Test it, don't assume: does a CLAUDE.local.md, or an untracked CLAUDE.md, reach every agent that reads the keys?
4. **Commits:** is a no-ticket-ID commit format a choice the operator can make per repo today? If not, what's the smallest change?
5. **agent-director specifically:** what it already has (bees hives, CLAUDE.md or AGENTS.md, contribution and commit rules), and how quorum fits around them.
6. **The simplest setup,** written as a short operator recipe, plus any quorum change it needs, each with its reason.

### Constraints

- **Investigation only:** no edits to quorum.
- **Never push anything, anywhere.** The investigation may clone agent-director into a scratch directory and try setup there, as a throwaway. Back up `~/.bees/config.json` first, register hives one at a time (bees#46), clean up only what it created, and confirm the config is byte-identical afterwards.
- **Prefer configuration over new mechanisms.** Any proposed quorum change states what breaks without it. No machinery for predicted cases.
- **Neutral:** whatever changes, quorum stays usable on any repo, and "no-trace" is a choice, not a fork.
- **Checkpoint 1** is the inventory, the trial's findings and the proposed recipe and changes, for the operator's approval.

## Direction after Checkpoint 1 (operator, 2026-12-15)

The operator found the Checkpoint 1 recipe confusing, and not what they had in mind. It was manual steps tied to agent-director's layout. The direction now is a **mode chosen in `/quo-setup`** ("keep quorum out of this repo") that then just works, on agent-director now and any repo later. The operator's points:

1. **A normal clone is fine.** The dedicated-folder step is an edge case: two `plans` hives in overlapping bees scopes. Handle it, if at all, as a fact, not as the first step.
2. **The sibling-to-repo hive option is supposed to work.** Fix the setup bug the trial found: bees checks a hive path against the cwd's repo even with `--scope`.
3. **One `/quo-setup` choice turns the mode on,** and everything quorum needs then lives outside the repo, with no hand steps.
4. **No assumptions about the project's docs.** agent-director doesn't keep a PRD or SDD like quorum's, and another project may have no guides at all. In this mode quorum keeps its own PRD, SDD and guides with its other out-of-repo files, and touches the project's docs only as any contributor would.
5. **Ticket IDs in commits stay as they are.** agent-director's own bees tickets aren't on GitHub either, and its commits carry their IDs. The operator contributes as an equal to agent-director's founder, so quorum's IDs in commit subjects are fine. No commit-format change.

**The design questions:**
- **One location for quorum's settings, tickets and docs,** outside the repo and reachable from it. How does every skill find it? Today every skill reads contract keys from the target's CLAUDE.md, and three orchestrators hard-fail without them.
- **Setup's sibling-to-repo fix.**
- **What else must change** so the mode "just works": every reader of the CLAUDE.md contract keys and of the doc locations, and the guide generation.
- **Simplest possible:** the fewest pieces, portable (no Claude Code-only file), and the default (in-repo) mode unchanged.

Checkpoint 2 is the design only, with no edits, for the operator's approval.

## Direction after Checkpoint 2 (operator, 2026-12-15)

**The operator's framing:** this isn't "quorum's artifacts inside or outside the project". It's **setting quorum up to work on someone else's project that doesn't use quorum.**

What follows from that:
- **Nothing goes in their CLAUDE.md.** Their CLAUDE.md, and any other project instructions, stay theirs, and quorum's agents follow them as any contributor would.
- **Setup discovers; it doesn't ask or impose.** The operator won't know where an unfamiliar project keeps its engineering, test or doc-writing rules, or its build and test commands. In this mode setup has to find them itself in the existing project: its CLAUDE.md or AGENTS.md, CONTRIBUTING, docs, CI config, Makefile and the like. It then points quorum's keys at what it finds.
- **Where the project has no such guide,** setup derives one from the project's own source: its actual conventions in code, tests and docs, not a stack template. It keeps that guide in quorum's private folder, so nothing is imposed on the project.
- **The same holds for quorum's PRD and SDD.** They're quorum's own working notes about the project, derived from its code, and kept privately.

Checkpoint 2's mechanism (the private folder, `quorum.md` as the switch, the locator sentence, in-repo-only staging, the sibling fix) stands unless this framing changes it. Revise the design around this framing, and show how setup's discovery works as a goal, not a procedure.

## Approved design (operator, 2026-12-15)

Checkpoint 3 (`~/.quorum-overseer/beg8-checkpoint-3.md`) is approved, with these decisions:
- no guard Issue in this mode;
- the names `<repo>-quorum/` and `quorum.md` are kept;
- **derived guides bring good practice as well as the project's own conventions.** The operator's words: "I would want to have these written guides also incorporate known best practices - so like if the repo literally had no guide, and the code is being written in ways that aren't good, we shouldn't just adopt poor habits because they do, but there needs to be some balance because it's their project. Like when a human engineer works on someone else's repo, they don't just throw out common sense and best practices because the repo doesn't already use them."

**Delivery:** batch 1 is the sibling-hive fix (setup only); batch 2 is the mode (inventory-anchored, both orchestrator bodies). Shipped text stays project-neutral.

**Batch 1 merged (2026-12-15):** the sibling-hive fix, c61f285 (setup +28: run bees from inside the repo, except colonize-hive for a hive outside it, from a directory containing the path). Operator "ok"; one cold round, no findings; Full test 680 on main (overseer). Upstream: gabemahoney/bees#58. Delete the sentence when bees validates --path against --scope. Batch 2 (the mode) in progress.

## Closed (2026-12-16)

Batch 2 merged by fast-forward from fc5ab15 to 2ec2ca8 (three commits: 707347d the mode, 6506647 the side repo as one goal and the reference file, 2ec2ca8 the /review-quorum-changes cuts), with the operator's "yes". The work was Worker 3's; its checkpoints are ~/.quorum-overseer/beg8-checkpoint-5.md, -6.md, -6b.md and -7.md. Full test passes on main (711), run by the overseer, who also read the shipped diff.

**Net shipped (batch 2): +735 words.** A default-mode run reads +426 of it, almost all the 18-word locator in 19 readers; setup's mode lives in `skills/quo-setup/references/someone-elses-project.md` (309 words), read only in this mode. Setup ends at 9,107 words; the orchestrator bodies' line counts are unchanged (374, 364).

### What landed

- `/quo-setup` asks whether the project uses quorum or is someone else's project. For someone else's project, quorum keeps `quorum.md` (the two settings sections), its hives and its private PRD, SDD and derived guides in `<repo>-quorum/` beside the main working tree; nothing of quorum's enters the repo.
- The side folder is a git repository. One goal line in `quorum.md` tells every agent to commit all of quorum's files there whenever it updates them, and never push. (Operator, 2026-12-16: "use that git repo to commit all of the artifacts when they are updated", rather than prescribed commit points.)
- Setup finds the project's own rules and commands and confirms them with the operator, with sources. Missing guides are derived from the project's code: its sound conventions plus well-established good practice where its habits are poor.
- Every reader of the settings carries the locator sentence, pinned by `tests/test_contributor_mode.py`. fix-issue gives reviewers the `## Files changed` union, as execute does. Return lines allow absolute paths for files outside the repo.

### Operator decisions along the way

The folder name stays `<repo>-quorum`. The side folder is a git repo (not a recorded review limit). The design was cut back after the operator's "lots of extra words" and over-prescription questions: setup's text moved to a reference file, commit points became one goal, and the worktree anchors and staging qualifier were cut as predictions. Those questions also produced the contributor-only `/review-quorum-changes` skill (155bdf0) and the CLAUDE.md evidence-bar sentence (fc5ab15).

### Known, accepted

The `quorum.md` paths (`../<repo>-quorum/…`, relative to the repo root) don't resolve as written from a worktree elsewhere; the locator says where the folder is. It is a prediction, and no run has shown it.

### Sync

Safe now: default mode is unchanged apart from the locator sentence and two return-line clauses. No manifest field or gate changed. It goes with the next `--refresh-skills`.

### Watch

The first real run: `/quo-setup` on an agent-director clone, answering Someone else's project. Check that:
- discovery finds its CLAUDE.md, engineering, test and user-docs guides and the sandbox wrapper;
- the side repo is created and committed;
- quorum's commits in agent-director contain only code;
- reviewers see the private-doc edits.
