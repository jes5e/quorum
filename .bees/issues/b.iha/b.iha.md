---
id: b.iha
type: bee
title: Commit subjects follow the project's own commit rules where it has them; quorum's ID moves where its readers find it
status: open
created_at: '2026-12-17T13:59:43.866883'
schema_version: '0.1'
reference_materials: null
guid: ihaz94a95uutnmh54gy36img51tnj4mq
---

## Description

Quorum's commit subjects are fixed strings, such as `Fix issue: <title> (<issue-id>)` and `Plan <bee-id>, Epic N, Task M — <title> (<task-id>)`. A repo with its own commit rules rejects them. The first case is agent-director (someone-else's-project mode): its commits must be `type(<scope>): <imperative description>`, and for an outside contributor the scope is the public GitHub issue number, `fix(#94): …`. Rewording commits after each run is not acceptable.

**Operator direction (2026-12-17):** keep it simple, along the lines of "…unless the repo already defines its own commit rules". This changes the commit-format operator policy in CLAUDE.md's `## How skill prose is written` (kind 4).

## The one real constraint

Quorum finds its own commits by the parenthesised `(<ticket-id>)` token in the subject. For example, the post-completion scope reads execute's Task commits by their `(<task-id>)` tokens and fix-issue's `**Progress:**` commits. When the subject follows the repo's rules, quorum's ticket ID has to live somewhere every such reader can find it. The body is the likely place.

## Goal

- Where the project has its own commit rules (its agent instructions, contributor guide, or the guides `## Documentation Locations` names), quorum's commit subjects follow them, and quorum's ticket ID goes where its own readers find it.
- Every reader of quorum's commit IDs keeps working.
- A repo without rules of its own keeps today's subjects exactly.

## Evidence

- agent-director decider-1, 2026-12-17: the #94 plan would have needed every quorum commit reworded.
- Gabe's agent-director bot agreed `#N` is a safe scope; Gabe's own yes is pending.
- The operator asked for the simple goal form, not the configurable template the decider requested.

## Constraints

- **Fix the class:** list every place quorum writes or reads a commit subject or its ID, in both orchestrator bodies, their references, `hive_commit.py` (its encode-commit subject docstring calls it "a contract shared"), file-issue, plan, breakdown, tests, the README and the SDD.
- The orchestrator bodies change, so the inventory-anchored process applies: REWRITE-BRIEF §5 and §6 go in every reviewer dispatch.
- Run `/review-quorum-changes` by a fresh agent on every checkpoint.
- No template or placeholder machinery: the agent reads the project's rules.
- Validate on agent-director (#94) before calling it done.
- While the README is open: its first-decider paragraph omits the tracker and the quorum workflow the first decider now records (`f19a811`). Add them if a few words do it.

