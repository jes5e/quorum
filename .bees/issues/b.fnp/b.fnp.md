---
id: b.fnp
type: bee
title: 'Scratch namespace has two definitions on macOS; gauge reader and producer
  disagree (GitHub #14)'
status: open
created_at: '2026-12-19T19:06:19.874921'
schema_version: '0.1'
reference_materials:
- value: https://github.com/jes5e/quorum/issues/14
  resolver: github-issue
guid: fnpv214my5gztirabfef3coup293p6sy
---

External reference: GitHub Issue https://github.com/jes5e/quorum/issues/14

On macOS, quorum's scratch namespace has two definitions that disagree: CLAUDE.md's literal `/tmp/.quorum`, and the helpers' `tempfile.gettempdir()`. Under Claude Code's Bash sandbox, the gauge reader therefore never finds the producer's file and reports `missing`, which reads as "not configured". The issue and the overseer's review comment (2026-12-19) carry the evidence and the fix shape.

## Approved direction (operator, 2026-12-19: "fix it the way we normally do")

The overseer's review comment on #14:
1. One literal definition in CLAUDE.md `## Scratch-file convention`: `/tmp/.quorum` on POSIX, `%TEMP%\.quorum` on Windows. Carry it into the review-criteria bullet and `docs/doc-writing-guide.md` `## The context-gauge file contract`.
2. README: an operator running Claude Code's sandbox must allow writes to `/tmp/.quorum`. That's operator-owned; no skill arranges it.
3. Then the helpers: `context_gauge.py` `gauge_dir()` and `ticket_bodies.py`, with their tests. Also the issue's Finding 2: `missing` names the searched directory and checks installer state before saying no producer is configured. Change the installed copy and the checkout copy together.

Watch for the gap the review named: `ticket_bodies.py` writes from inside the sandbox, so it depends on step 2.

## Process

This is a contract change to the scratch-file convention, so it's a hand edit on a branch with cold reviews and `/review-quorum-changes`. Checkpoint 1 is design plus the reader/writer inventory, with no edits.

