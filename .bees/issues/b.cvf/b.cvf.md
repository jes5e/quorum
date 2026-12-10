---
id: b.cvf
type: bee
title: quo-setup fast path re-colonize rewrites .hive/identity.json and drops allowed_resolvers
parent: null
reference_materials: null
created_at: '2026-09-03T23:39:36.409791'
status: done
schema_version: '0.1'
guid: cvfmnfyztkk5y6df17xa2w8otareiymg
---

## Description

`/quo-setup`'s new-machine fast path re-registers an already-colonized hive by running `bees colonize-hive --name <hive>` against the existing on-disk hive. That call rewrites the hive's `.hive/identity.json` marker and drops fields the original colonization wrote — observed: the Specs hive lost its `"allowed_resolvers": ["bees"]` entry.

## Current behavior

Running the fast path in a fresh git worktree of this repo (2026-09-03, during the Issue b.y2q fix run) left `.bees/specs/.hive/identity.json` modified in the working tree with the `allowed_resolvers` array removed; `tiers`, `status_values`, and the rest were preserved. The run excluded the change from its commits; had it been swept in by a hive-directory stage (`hive_commit.py` stages whole hive paths), the Specs hive would have silently lost its resolver allowlist on the branch.

## Expected behavior

Re-registering an existing hive on a new machine must not modify the hive's identity marker. Either the fast path calls a registration-only bees operation (if one exists), or it passes the existing marker's settings (`allowed_resolvers`, tiers, status values) through unchanged, or it verifies the marker is byte-identical after the call and fails loudly if not.

## Impact

Correctness. `allowed_resolvers` governs which `reference_materials` resolvers a hive accepts. Losing it only loosens the restriction: the project's own rule goes unenforced in that checkout, and the committed marker churns. (Corrected 2026-12-09: this paragraph first said Plan Bees could fail validation, but Plan Bees live in the plans hive, which carries no restriction.) The loss is invisible unless someone reads the marker diff or the registration. Every worktree-based parallel run hits this path.

## Suggested fix

1. In `skills/quo-setup/SKILL.md` fast path (`#### Offer to re-register`/colonize step): replace the bare `colonize-hive --name` re-registration with whatever bees exposes for register-existing (check `bees colonize-hive --help` and `bees update-config --help`), or read `.hive/identity.json` first and re-supply its `allowed_resolvers` / tiers / status values on the call.
2. Add a post-step check: `git diff --quiet -- <hive>/.hive/identity.json` (or an equivalent read-back) and surface a warning if the marker changed.
3. Consider the same for `skills/quo-setup/scripts/detect_fast_path.py` if it participates in the rewrite.

## Background and rationale

Surfaced by the `/quo-fix-issue b.y2q` run in worktree `quorum-gauge-crash` on 2026-09-03; the run reported it as an unstaged side effect and deliberately excluded it. The same fast path runs at the start of every worktree-isolated quorum run, so the exposure recurs on every parallel run.

## Second occurrence (2026-12-09)

Reported by the Agent Director session, from an event_consumer_service worker (notifications-ecs31): registering the hives in a new worktree with `/quo-setup`'s fast path (`colonize-hive`, then `set-types` and `set-status-values` for issues, plans and specs) left `.bees/specs/.hive/identity.json` without `allowed_resolvers`. The project's workaround, now in its CLAUDE.md ("New checkout or worktree"), is `git checkout .bees/specs/.hive/identity.json` after colonizing.

**The three questions:**
- **How often:** every fast path on an existing hive; seen in two projects (quorum 2026-09-03, event_consumer_service 2026-12).
- **Announces itself:** no. It shows only in a marker diff.
- **Recovered unaided:** no. One run excluded the change by hand; the other project wrote a workaround into its CLAUDE.md.

`bees colonize-hive -h` now shows `--allowed-resolvers JSON`, so the fast path can pass the existing marker's settings through. The fix is still to be scoped as a small batch: one goal sentence in the fast path ("re-registering leaves the hive's identity marker unchanged"). An upstream bees report is also worth filing if `colonize-hive` on an existing marker is meant to keep its fields.

## The fuller picture (event_consumer_service's agent, via the operator, 2026-12-09/10)

- **Enforcement comes from the per-machine registration, not the marker.** bees enforces `allowed_resolvers` from `~/.bees/config.json`; the reporter reads the bees source as `src/config.py` around L1039 and `mcp_ticket_ops.py` around L514 (verify before relying on them). A fast-path registration records no restriction, so the worktree's specs hive accepts any resolver. Seen 2026-12-10: in `~/.bees/config.json` the main checkout's specs scope has `allowed_resolvers ['bees']`, and every fast-path worktree has `None`.
- **The marker rewrite is the visible half.** colonize also rewrites `identity.json` without the key. The `git checkout .bees/specs/.hive/identity.json` workaround restores the file but **not** the enforcement.
- **Asked for:**
  - before colonizing, read each committed `.bees/<hive>/.hive/identity.json` and pass its `allowed_resolvers` through `--allowed-resolvers`;
  - afterwards, check that `.bees` is unchanged in git and that the registration records the same list;
  - say how to repair a worktree registered by the old fast path (abandon the hive, re-colonize with the list, rerun `set-types` and `set-status-values`);
  - test on a fresh worktree of a repo with a restricted specs hive.

  These are the reporter's steps. The skill states the goal; the worker decides what text, if any, beyond that is earned.

## Closed (2026-12-09)

Merged by fast-forward to `f74e915`, after a rebase onto `21c5c75`. The operator gave "ok" at Checkpoint 1 and "merge it". The work was Worker 2's; its checkpoints are `~/.quorum-overseer/bcvf-checkpoint-1.md` (the reproduction and design) and `-2.md`. There was one cold round: one wording nit, declined because a fresh agent following the drafted text passed the flag. Full test passes on `main` (668), run by the overseer, who also read the full diff.

**Net shipped: +44 words** in `skills/quo-setup/SKILL.md` (cap 9,498 → 9,542). `docs/sdd.md` −10: its false "the hive's allowed resolver is `bees`, so a Plan Bee can point at a Spec Bee" sentence is cut.

### What landed

At the head of `#### Re-register each on-disk hive`: "`colonize-hive` keeps an existing marker's tiers and status values but drops its `allowed_resolvers` and `description`, from both the marker and this machine's registration, which is where bees enforces resolvers. Pass any the marker has, so each hive stays as restricted as its committed marker."

### How it was verified

The bug and the fix were reproduced on fresh worktrees of quorum.

- **Before the fix:** the registration had no restriction, the marker diff appeared, and a `file-path` resolver was accepted.
- **After the fix:** the registration has `["bees"]`, `.bees` is clean, and the same resolver is rejected.
- **A fresh agent** followed the drafted text and passed the flag for specs only.
- **`~/.bees/config.json`** is byte-identical before and after.

### Where bees enforces (bees-md 0.8.4)

- `mcp_ticket_ops.py` L467–482 and L822–838 check `allowed_resolvers` from the per-machine registration.
- `colonize_hive_core` Step 0 defaults the tiers and status values from an existing marker, but not `allowed_resolvers` or `description`.

### Declined

- a post-check step (a miss now shows as a marker diff, and checking the registration means reading bees' private config);
- repair text in the skill;
- a slow-path sentence (predicted);
- a detector field;
- the "canonical defaults verbatim" wording nit;
- a custom resolver unregistered on the machine now fails loudly (`unknown_resolver`), which is predicted and self-explaining.

### Repair for checkouts registered by the old fast path

Short-lived worktrees need nothing. For a long-lived checkout, from inside it:
1. Run `bees abandon-hive --hive <h>` for each hive.
2. Rerun `/quo-setup`. The fast path is eligible again.

The `git checkout .bees/specs/.hive/identity.json` workaround restores the file, not the enforcement. It can go once the fixed skill is synced.

### Upstream

A bees report is drafted in Checkpoint 1 ("`colonize-hive` on an existing marker drops `allowed_resolvers` and `description`"), for the operator to file. Once bees keeps the fields, delete the sentence.

### Later, not done here

`colonize-hive` already restores the tiers and status values from the marker. That makes the fast path's `set-*` calls and most of the unknown-hive walkthrough redundant: a possible ~−300-word simplification, as its own ticket if wanted.

## Follow-up (2026-12-09): the canonical block's "verbatim" contradicts the new sentence

event_consumer_service's fresh-eyes review of the merged text caught a contradiction. `#### Re-register each on-disk hive` says to pass each marker's `allowed_resolvers`, but the canonical-hives line still says "apply the canonical defaults verbatim", and the specs command shows no `--allowed-resolvers`. An agent copying the block exactly would register an unrestricted specs hive.

This is the round-1 nit that Worker 2 declined, after a fresh agent passed the flag anyway. A second independent reviewer has now flagged it, and ecs wrote a workaround into its CLAUDE.md because of it. That's a real cost for a 3-word rewording inside one step, with no new rule.

**Fix:** "apply the canonical tiers and status values verbatim" (+3). The command block itself stays without the flag (role-play (b): repos without a restriction). Operator "yes" 2026-12-09, Worker 2.

Declined: setup's closing "Anything else?" stalling an unattended session. It's loud (the worker asks its decider), no run shows a cost, and ecs's CLAUDE.md covers it.

**Follow-up merged (2026-12-09):** 4ed6289 (+3), then 6081153 cut both sentences on the canonical line (net −16, operator kept the cut). Setup cap 9,526. Full test 668 on main (overseer). ecs told to drop its --allowed-resolvers and git-status CLAUDE.md lines after --refresh-skills.
