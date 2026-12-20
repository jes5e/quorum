---
id: b.fnp
type: bee
title: 'Scratch namespace has two definitions on macOS; gauge reader and producer
  disagree (GitHub #14)'
parent: null
reference_materials:
- value: https://github.com/jes5e/quorum/issues/14
  resolver: github-issue
created_at: '2026-12-19T19:06:19.874921'
status: open
schema_version: '0.1'
guid: fnpv214my5gztirabfef3coup293p6sy
---

External reference: GitHub Issue https://github.com/jes5e/quorum/issues/14

On macOS, quorum's scratch namespace has two definitions that disagree: CLAUDE.md's literal `/tmp/.quorum`, and the helpers' `tempfile.gettempdir()`. Under Claude Code's Bash sandbox, the gauge reader therefore never finds the producer's file and reports `missing`, which reads as "not configured". The issue and the overseer's review comment (2026-12-19) carry the evidence and the fix shape.

## Approved direction (operator, 2026-12-19: "fix it the way we normally do")

The overseer's review comment on #14:
1. One literal definition in CLAUDE.md `## Scratch-file convention`: `/tmp/.quorum` on POSIX, `%TEMP%\.quorum` on Windows. Carry it into the review-criteria bullet and `docs/doc-writing-guide.md` `## The context-gauge file contract`.
2. **Quorum detects it, not a README.** The operator, 2026-12-19: "a human reading the readme and following directions is so not how things are done in 2026/7. Quorum should fail and instruct the user to set this up (or offer to fix it for them if it can) whenever it isn't allowed off the bat." Where the sandbox refuses writes to the scratch folder, quorum stops and tells the user exactly how to allow it. Where it can, for example by adding the allowance to the user's Claude Code settings with their approval in that session, it offers to do it. It never silently falls back to another folder. The worker designs where the check lives (setup, and the first refused write). The settings change is the user's to approve, so no relay or other session can approve it.
3. Then the helpers: `context_gauge.py` `gauge_dir()` and `ticket_bodies.py`, with their tests. Also the issue's Finding 2: say where a `missing` reading looked, and check installer state before saying no producer is configured.
   - The `read` result is a four-value stdout contract (an integer, `no-reading`, `stale` or `missing`; `quo-execute/references/context-guard.md`). Both orchestrators' guard steps and the decider takeover and handoff skills branch on it. Finding 2 must keep that contract, or change every reader in the same pass.
   - The misdiagnosis lives in reader prose (`context-guard.md`'s "`missing` means no producer is configured", and takeover's advice to run `--configure-gauge-producer`).
   - The status-line producer and the installed skills run main's copy, so the fix reaches both at merge (the containers at the operator's `./run --refresh-skills`). A live check before merge must run producer and reader from the same tree.

Watch for the gap the review named: `ticket_bodies.py` writes from inside the sandbox, so it depends on step 2.

## Process

This is a contract change to the scratch-file convention, so it's a hand edit on a branch with cold reviews and `/review-quorum-changes`. Checkpoint 1 is design plus the reader/writer inventory, with no edits.

