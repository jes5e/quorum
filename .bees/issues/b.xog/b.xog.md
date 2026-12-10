---
id: b.xog
type: bee
title: Setup's fast path re-registers each hive from its own marker (no --name override, no redundant set-* calls)
parent: null
reference_materials: null
created_at: '2026-12-09T22:09:11.115699'
status: done
schema_version: '0.1'
guid: xogydrp2v9z8jpuwb5vb7x81xwjz4ggg
---

## Description

`/quo-setup`'s new-machine fast path re-registers each committed hive with `bees colonize-hive --name <hive> ...` and then runs the canonical `set-types` / `set-status-values` calls. That overrides what the committed marker already says, and live_edit saw it do harm.

### Evidence

- **live_edit, 2026-12-09** (its reply to the b.cvf sync): the fast path's `colonize-hive --name plans` rewrote a committed marker's `display_name` "Plans" to "plans", leaving a new diff. Colonizing without `--name` when a marker exists avoids it.
  - **Three questions:** seen once; loud (a marker diff); worked around by hand, and live_edit's playbook now carries "register Plans without the name flag".
- **b.cvf (Worker 2, bees-md 0.8.4 source):**
  - `colonize_hive_core` Step 0 already defaults `display_name`, `child_tiers` and `status_values` from an existing marker; Step 0 is where `allowed_resolvers` and `description` get dropped (`gabemahoney/bees#45`);
  - the canonical `set-*` calls write identical bytes on markers that match canonical;
  - the unknown-hive walkthrough, which asks the user for tiers and status values, is largely redundant for the same reason.

  Worker 2 estimated about −300 words (b.cvf Checkpoint 1, second-order note 1).

### Goal

The fast path re-registers each committed hive from its own marker, overriding nothing the marker says, and passes what `colonize-hive` would otherwise drop (b.cvf's sentence). Cut the explicit `--name`, the canonical `set-*` calls and the unknown-hive questions where the marker already answers them.

### Constraints

- **Fix the class:** list every carrier of the fast path's decisions first (the canonical and unknown-hive blocks, b.cvf's sentence, `detect_fast_path.py` and its tests, the SDD's setup bullet, the README), and give the decision one home.
- **A marker that lacks or differs from canonical values** is a behavior change. Name what happens to it (for example, a hand-made or legacy marker), and keep the user's say where the marker doesn't answer.
- **Verify on fresh worktrees of this repo:** no `.bees` diff; the specs hive is restricted; `get-types` and `get-status-values` match. Back up `~/.bees/config.json` and leave it byte-identical, as in b.cvf.
- **Run registrations one at a time.** `~/.bees/config.json` has no locking (`gabemahoney/bees#46`), and parallel re-registrations lose writes.
- **Process:** a hand edit with cold reviews under the exit rule. Checkpoint 1 is the reproduction and design, with no edits, for the operator's approval.

### Declined at filing

Finding the repo root when `/quo-setup` runs from a subfolder (event_consumer_service, 2026-12-09): seen once, loud, worked around. The operator agreed to leave it until it recurs.

## Closed (2026-12-10)

Merged by fast-forward from `6488875` to `d317f18`. The operator gave "yes" at Checkpoint 1, with the one-at-a-time clause cut, and "merge it". The work was Worker 2's; its checkpoints are `~/.quorum-overseer/bxog-checkpoint-1.md` (the reproduction and design) and `-2.md`. One cold round returned one wording finding, which was applied. Fresh agents reran role-plays (a)–(d) from the drafted text. Full test passes on `main` (668), run by the overseer, who also read the full diff.

**Net shipped: setup −518 words** (cap 9,526 → 9,008). `docs/sdd.md` −6.

### What landed

`#### Re-register each on-disk hive` is now two sentences:
- Re-register each hive from its own committed marker. Colonize without `--name`, which would overwrite the display name, and pass the `allowed_resolvers` and `description` that colonize drops.
- Then validate the canonical hives as `#### Create or validate` does, so the user decides any change to a marker that lacks a value or differs from `## Valid configuration`.

Both OS code blocks, the canonical `set-*` calls and the unknown-hive walkthrough are cut.

### Behavior changes

- A legacy or divergent canonical marker now gets a question, where before it was silently rewritten.
- A non-canonical hive is registered from its marker with no questions.

### Declined

- "Run the registrations one at a time." It orders only one run's own calls, and the failure live_edit saw was two sessions overlapping. That belongs to whoever starts the sessions (live_edit's playbook already has the rule), and the fix is upstream, `gabemahoney/bees#46`.
- A marker with no `display_name`: colonize fails loudly. Predicted.
- The role-play agents' notes.

### Sync

Safe now. Setup isn't part of any run. After `--refresh-skills`, live_edit can drop its playbook note "register Plans without the name flag".
