---
id: b.qqc
type: bee
title: 'Cleanup from prompt audit 1 and the article review: lint check-mode contradiction, CRITICAL markers, maintainer-only text, bees recipes, resolver names'
parent: null
reference_materials: null
created_at: '2026-12-10T13:09:18.483845'
status: done
schema_version: '0.1'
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

## Closed (2026-12-10)

Merged by fast-forward from `2408da8` to `e6ca7a6`: four commits, both droppable extras kept. The operator gave "ok" at Checkpoint 1 and "merge it". The work was Worker 3's; its checkpoints are `~/.quorum-overseer/bqqc-checkpoint-1.md` (the probe and design) and `-2.md`. One cold round returned three wording findings, all applied. Full test passes on `main` (668), run by the overseer, who also read the full diff.

**Net shipped: −1,143 words.**

| File | Δ |
|---|---|
| quo-file-issue | −483 |
| pm.md | −427 |
| engineer.md | −120 |
| plan-from-specs | −65 |
| analyst.md | −40 |
| test-writer-review | −5 |
| engineer-review | −3 |

The only addition is the lint step's +4. Docs: SDD −42, doc-writing guide −39, PRD −28.

### What landed

- **The lint step:** "Run the `Lint` and `Format` commands from CLAUDE.md `## Build Commands` in check mode, never autofix". It no longer names ruff, black or eslint.
- **Markers cut:** "(CRITICAL)" ×3 and "(HIGH PRIORITY)" / "Be aggressive here." The contract "required on every review" stays.
- **Maintainer-only text cut:** the "Future maintainers" lines in pm.md (R-355 and R-374 keep the rules), file-issue's maintainer asides, `### Cross-reference`, and the 130-word hedge on the dedupe query (now one sentence, confirmed by probe), plus plan-from-specs' migration paragraph.
- **Recipes cut:** pm.md's Spec Bee walk, analyst.md's parenthetical and engineer.md's four `update-ticket` blocks. Kept: the facts the help omits (`Invalid status 'in_progress'`; the multi-line query example doesn't run; a query can't filter on or report `reference_materials`).
- **Resolver names (item 5, by probe):**
  - bees accepts any resolver name on create, except in a hive with an allowed list;
  - its built-in GitHub resolver is `github`;
  - quorum keeps writing `github-issue` / `linear-issue` / `url`, as labels its own readers key on (fix-issue's GitHub close-out and a test pin);
  - the "future-proof" and "not yet" sentences are cut;
  - the SDD records the rejected `github` switch. Switching would pull the whole issue into context on every read, touch about ten readers, and add bees coupling. Revisit if a fix run shows the WebFetch digest losing something the fix needed, or a private repo WebFetch can't reach.

### Later, not in this batch

- file-issue's other spelled-out recipes and its Cancel-exit "Do NOT" bullets;
- a pre-existing label mismatch (`File anyway` vs `File new`).

### Sync

Safe now: text only, no contract string changed. Role files change, so every session re-reads them.
