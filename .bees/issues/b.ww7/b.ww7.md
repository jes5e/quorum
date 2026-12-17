---
id: b.ww7
type: bee
title: 'quo-setup: the bootstrap''s ''Skip permanently'' option isn''t permanent (re-offered every run)'
status: open
created_at: '2026-12-16T19:26:46.284596'
schema_version: '0.1'
reference_materials: null
guid: ww7qpo3141r6dr94qmj1tp57zhmf34y9
---

## Description

`/quo-setup`'s PRD/SDD bootstrap offers **Skip permanently — body-as-spec**, but nothing makes the skip permanent. The option leaves the same CLAUDE.md state as **Defer**, empty PRD and SDD values, and setup re-offers the bootstrap on every later run.

## Current behavior

`skills/quo-setup/SKILL.md`, under `### Bootstrap PRD/SDD from existing codebase (optional)`: option 3 says "I won't create any docs", and its branch says "Same CLAUDE.md state as Defer". The bootstrap runs again whenever the PRD or SDD is missing, so a user who chose "permanently" is asked again.

## Expected behavior

The label matches what happens. Either the skip is remembered and not re-offered, or the option is worded so it doesn't promise permanence.

## Impact

UX only: a user is re-asked a question they answered with "permanently". No run has reported it. It was found by sweep 2's evidence pass (`~/.quorum-overseer/sweep-2-evidence/D-setup.md`) and kept as user-facing in batch 1.

## Suggested fix

The simplest fix is to reword the option, for example "Skip for now — body-as-spec", or to merge it into Defer. Remembering the choice would need a new CLAUDE.md marker, which is a contract other skills don't read. Prefer the reword.

