---
id: b.cvf
type: bee
title: quo-setup fast path re-colonize rewrites .hive/identity.json and drops allowed_resolvers
parent: null
reference_materials: null
created_at: '2026-09-03T23:39:36.409791'
status: open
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

