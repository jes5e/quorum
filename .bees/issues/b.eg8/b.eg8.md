---
id: b.eg8
type: bee
title: 'Run quorum on someone else''s repo leaving no trace (only the code changes): investigate, first target agent-director'
status: open
created_at: '2026-12-15T21:43:26.502683'
schema_version: '0.1'
reference_materials: null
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

