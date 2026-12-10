---
id: b.qqc
type: bee
title: 'Cleanup from prompt audit 1 and the article review: lint check-mode contradiction, CRITICAL markers, maintainer-only text, bees recipes, resolver names'
status: open
created_at: '2026-12-10T13:09:18.483845'
schema_version: '0.1'
reference_materials: null
guid: qqc41p4gmcd7rz1o7s7g3fs4xp8g89hn
---

## Description

A cleanup batch from two sources:
- the operator's prompt audit of quorum (`/doctor prompt-audit`, the command the article "Unhobbling agent harnesses" ships; report at `~/.quorum-overseer/prompt-audit-1.md`);
- the held item from the article review: spelled-out bees recipes and booster words in the PM and Engineer role files.

Operator go 2026-12-10.

### Items

1. **`skills/quo-engineer-review/SKILL.md` Step 1 (audit finding 1).** "If the project has linters/formatters configured (ruff, black, eslint, etc.), run them". The reviewer role files say check mode only, never autofix (`agents/code-reviewer.md:14` and siblings). Fix both problems:
   - the contradiction between two texts the same agent loads: an autofix lands in the change under review as the Engineer's work;
   - the language-specific tool names (design rule 1).

   Check the other two review skills for the same step.
2. **"(CRITICAL)" on three of eight checklist headings** in the same skill (finding 4). Cut the markers. "Required on every review" is a contract and stays.
3. **Maintainer-only text shipped to agents:**
   - `agents/pm.md`'s two "Future maintainers MUST NOT …" lines (finding 5; the rules live in `docs/inventory/agents-roles.md` R-355 and R-374);
   - `skills/quo-file-issue/SKILL.md` `### Cross-reference` (finding 6, about −102);
   - `skills/quo-plan-from-specs/SKILL.md` L17's migration-relative paragraph (finding 7, about −44).
4. **Recipes and boosters (the article follow-up):**
   - `agents/pm.md`'s spelled-out `bees show-ticket` walk (around L34–59);
   - `agents/engineer.md`'s four `bees update-ticket` calls (around L35–52);
   - booster words in pm.md, engineer.md and `/quo-file-issue`.

   Under CLAUDE.md's "orientation, not recipes": keep any fact the bees help omits or gets wrong (for example, pm.md L163's "the help's multi-line example does not run as written"), and keep literal contract strings and their MUSTs.
5. **Investigate first: resolver names (from audit flag F1).**
   - bees now has a built-in `github` resolver (`bees get-resolvers`: `file-path`, `github`, `bees`).
   - `/quo-file-issue` writes `github-issue`, `linear-issue` or `url` (L327 table, L333 "no concrete resolver exists … future-proofs existing Issue tickets"). The same "may not yet have a concrete resolver" sentence is in `agents/engineer.md:19`, `agents/analyst.md:30` and `agents/pm.md:62`.
   - Check whether `create-ticket` accepts an unregistered resolver name today.
   - Then decide, with evidence:
     - is the "future-proof" bet still right;
     - should GitHub URLs use `github`;
     - can the four "not yet" sentences go.

   This may change what a downstream agent writes, which is a contract. Take it to Checkpoint 1 before any edit.

### Constraints

- Every item is a cut or a reword with its reason. No new rules.
- Fix the class for each decision. Grep every carrier: the review skills, the role files, both orchestrator bodies, the README, the SDD and the tests.
- Lower each changed file's cap in `tests/test_prose_size.py`.
- Hand edit with cold reviews under the exit rule. Checkpoint 1 is the item-5 findings plus the design for items 1–4, with no edits, for the operator's approval.

### Out of scope

Audit flag F2 (takeover's "RE-OPEN", kept: it has a reason); the routing trailers and "NEVER push" (structural guard and operator policy); the operator's non-quorum skills.

