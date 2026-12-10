---
id: b.otz
type: bee
title: 'Setup on a new project: talk the project through instead of detecting the stack; generated engineering guide guards file and function size'
parent: null
reference_materials: null
created_at: '2026-12-09T15:51:29.153002'
status: done
schema_version: '0.1'
guid: otz8q4xz1pwvty36b92fy87ek7euqqe2
---

## Description

Two changes to `/quo-setup`, both asked for by the operator on 2026-12-09 before starting a new C++ project from an empty folder.

### 1. On an empty or near-empty repo, setup talks the project through with the user

**Today:**
- Setup works out the stack only from files: CLAUDE.md, the SDD, or a manifest (`skills/quo-setup/SKILL.md` `#### Generating docs`, `#### Detect the stack`). An empty repo has none of them.
- So the four generated guides have no stack to fit, and nothing tells the agent to ask.
- Build Commands falls to "Other / unknown: no defaults", so the user types five commands with no suggestions. C++/CMake has no row in that table.
- The near-greenfield branch already skips the PRD/SDD bootstrap and points to `/quo-plan`. That part stays.

**Wanted:**
- On a near-greenfield repo, setup holds a conversation, not a series of multiple-choice gates. It asks what the project will be: its purpose, language, build system, test framework, and any conventions the user already holds.
- The user can ask questions and get help deciding (for example, which language or test framework fits the idea).
- Setup then uses what was agreed wherever it would otherwise detect the stack: the generated guides and the Build Commands suggestions.
- Free-text discussion is prose, not `AskUserQuestion` (CLAUDE.md `## AskUserQuestion usage`).
- The existing multiple-choice decisions elsewhere in setup are out of scope unless the design shows one of them is the conversation's natural end.

**Evidence and kind:** an operator request for new behavior (a new feature's design), not a run failure. No contract is involved; the stack the conversation agreed is recorded where it lands (the guides and Build Commands), with no new CLAUDE.md field.

**Likely shape:** one goal sentence in the near-greenfield branch. With the stack known from the conversation, the agent can suggest commands for any stack, so the stack table's "(none of the above): no defaults" row may be cut, or the whole table turned into a goal. Checkpoint 1 decides.

### 2. The generated engineering guide sets file and function size limits, guarded by a test

**Today:** the engineering-guide topic list in `#### Generating docs` names module boundaries but no size limits. Nothing in a generated guide keeps files small.

**Evidence (live_edit, a Rust repo run on quorum):**
- Source files grew to thousands of lines, and agents had to read and edit them in pieces.
- The operator got it under control with budgets that a test enforces. `docs-internal/engineering-best-practices.md` § Module size: `tools/size-budgets.json` and `tools/tests/test_file_sizes.py` fail on growth. Files already over budget carry frozen ceilings that only go down.
- **The three questions:** it happened across the codebase, over months; it was silent until files were already large; it didn't recover unaided (the operator built the guard).

**Wanted:**
- The generated engineering guide sets limits on file and function size, chosen for the stack, with the reason: a file small enough for an agent to read and change whole.
- The limits are guarded by a test that fails on growth, not by prose alone.
- No project's figures go into skill text.

**Open for Checkpoint 1:** who builds the guard, and when.
- Setup generates guides; it doesn't write project code.
- A guide that names a guard nobody builds leaves a gap between setup and the implementers.
- Choose the smallest route that gets the guard built.

### Constraints

- Restructure, don't append. Find every reader of the stack decision in setup (`#### Detect the stack`, `#### Generating docs`, the near-greenfield branch, the bootstrap options' wording) and the README's setup description, and give the decision one home.
- Design rules 1–3: any stack, paired shell snippets, project-neutral. No live_edit numbers, no C++-specific text.
- `/quo-setup` is not an orchestrator body; the orchestrator inventory process doesn't apply. It is still a hand edit with cold reviews under the exit rule.
- Raise the prose cap only with the reason stated.
- Checkpoint 1 is the design, with no edits, for the operator's approval.

### First run

The operator's new C++ project, started from an empty folder with `/quo-setup`, then `/quo-plan`. The overseer watches it as a validation run.
## Closed (2026-12-09)

Merged by fast-forward from `7c26243` to `e3eab32`, with the operator's "yes" at Checkpoint 1 and "yes" to merge. The work was Worker 1's; its checkpoints are `~/.quorum-overseer/botz-checkpoint-1.md` (the design) and `-2.md`. There were three cold rounds: two with behavior findings, then a wording-only round that closed the lane. Full test passes on `main` (668), run by the overseer, who also read the full diff.

**Net shipped: −127 words** in `skills/quo-setup/SKILL.md` (cap 9,625 → 9,498). README +56, `docs/sdd.md` +71, `docs/prd.md` +8; CONTRIBUTING.md −42 (its bullet defending the stack table is deleted).

### What landed

- **`### The project's stack`** comes before Documentation Locations and is the one home for the stack. It reads the stack from the repo's files. In prose, not `AskUserQuestion`, it talks through what the files don't show: language, build system, test framework, linter, conventions. In a new repo it starts from what the project is for. It recommends when the user is unsure; the choice is the user's.
- **Generated guides and the Build Commands suggestions** both use that section. The 11-row stack table and its polyglot paragraph are gone; the walkthrough recommends what the settled stack conventionally uses.
- **Fixes an ordering bug:** guides used to be generated before the near-greenfield check, so on an empty repo they had no stack at all.
- **The engineering guide** sets file and function size limits fitted to the stack, with the reason (a file small enough for an agent to read and change whole). It names the check that guards them: the linter's rule through `Lint` where one exists, otherwise a small test through `Full test`.
- **The guard:** after `## Documentation Locations` is written, setup files an Issue with `/quo-file-issue` to build the guard. Round 2 caught a first version filed before that section existed, where file-issue would hard-fail.

### Declined

- A CLAUDE.md stack field: nothing reads it.
- The only-goes-down ceiling for files already over a limit: cut by the operator. Whoever builds the guard meets it loudly on the first run.
- A rule against a duplicate guard Issue on re-generation: predicted.
- Adding the stack section to the gauge-only path's skip list: that path already stops.

### Watch: the operator's new C++ project (empty folder → `/quo-setup` → `/quo-plan`)

- The conversation happens in prose, and the stack is agreed before any guide is generated.
- The guides name the real tools; the Build Commands suggestions are CMake/CTest ones.
- The guard Issue is filed, and someone builds it.
- In a folder that isn't a git repo, file-issue's commit fails after the ticket is created (loud). The operator runs `git init` first.

### Sync

Safe now: setup isn't part of any run, so nothing mid-run can break. The host takes it at merge; containers at their next sync or rebuild.
