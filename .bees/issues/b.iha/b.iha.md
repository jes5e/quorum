---
id: b.iha
type: bee
title: Commit subjects follow the project's own commit rules where it has them; quorum's ID moves where its readers find it
parent: null
reference_materials: null
created_at: '2026-12-17T13:59:43.866883'
status: open
schema_version: '0.1'
guid: ihaz94a95uutnmh54gy36img51tnj4mq
---

## Description

Quorum's commit subjects are fixed strings, such as `Fix issue: <title> (<issue-id>)` and `Plan <bee-id>, Epic N, Task M — <title> (<task-id>)`. A repo with its own commit rules rejects them. The first case is agent-director (someone-else's-project mode): its commits must be `type(<scope>): <imperative description>`, and for an outside contributor the scope is the public GitHub issue number, `fix(#94): …`. Rewording commits after each run is not acceptable.

**Operator direction (2026-12-17):** keep it simple, along the lines of "…unless the repo already defines its own commit rules". This narrows the commit-format operator policy (a kind-4 rule) that the skill bodies carry. CLAUDE.md only names the kind, so it needs no edit.

## The one real constraint

Quorum finds its own commits by the parenthesised `(<ticket-id>)` token:
- execute's post-completion scope finds Task commits by their `(<task-id>)` tokens;
- fix-issue's boundary check and its GitHub-close fallback `--grep` for `(<issue-id>)`.

When the subject follows the repo's rules, quorum's ID has to stay where those readers find it. `git log --grep` matches the body as well as the subject, so an ID in the body may need no reader change at all. Wording that says "subject token" and the pinned test strings would change.

## Goal

- Where the project has its own commit rules, quorum's commit subjects follow them, and quorum's ticket ID stays where its own readers find it.
- A commit follows the rules of the repo it lands in.
- Every reader of quorum's commit IDs keeps working.
- A repo without rules of its own keeps today's subjects exactly.

## Evidence

- agent-director decider-1, 2026-12-17: the #94 plan would have needed every quorum commit reworded.
- Gabe's agent-director bot agreed `#N` is a safe scope; Gabe's own yes is pending.
- The operator asked for the simple goal form, not the configurable template the decider requested.

## Constraints

- **Fix the class:** list every place quorum writes or reads a commit subject or its ID. That means both orchestrator bodies, their references, `hive_commit.py` (whose encode-commit subject has no ID and no reader keyed on it), file-issue, plan, breakdown, tests and the SDD. `docs/sdd.md:239` documents a stale subject-prefix fallback.
- The orchestrator bodies change, so the inventory-anchored process applies: REWRITE-BRIEF §5 and §6 go in every reviewer dispatch.
- Run `/review-quorum-changes` by a fresh agent on every checkpoint.
- No template, placeholder or settings machinery: the agent reads the project's rules.
- Validate on agent-director (#94) before calling it done.

