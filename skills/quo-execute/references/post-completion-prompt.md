# Post-completion reviewer prompt skeleton (shared by `/quo-execute` and `/quo-fix-issue`)

`/quo-fix-issue` dispatches one fresh `general-purpose` reviewer with this prompt after every unit is closed out, and `/quo-execute` dispatches one at each Epic boundary, over that Epic. The prompt must be self-contained because the reviewer sees nothing else from the run. Fill the parameters below, then send the skeleton verbatim.

## Parameters

| Parameter | `/quo-fix-issue` value | `/quo-execute` value |
|---|---|---|
| `<unit-commits>` | the commits `**Progress:**` records | the commits whose messages carry the Epic's Tasks' `(<task-id>)` tokens |
| `<unit-noun>` | `fix` | `Epic` |
| `<spec-source>` | `the issue body, or bodies in batch mode — read each via bees show-ticket --ids <id>. Issue IDs in this session: <issue-id-1> <issue-id-2> ...` | `the Epic body and its Task bodies — read them via bees show-ticket --ids <epic-id> <task-id-1> <task-id-2> .... The spec the Plan Bee's reference_materials name is the secondary source; consult it when the diff vs. those bodies is ambiguous.` |
| `<compromise-tracker-path>` | the manifest's `**Compromise tracker:**` field, passed as a path, never as inlined contents | the same |
| `<scope-notes>` | empty | `This review covers one Epic of Plan Bee <bee-id>. In PHASES 1–4, challenge only tracker entries numbered above <n> (the manifest's **Compromises reviewed:**); earlier entries were challenged at an earlier Epic's review. In PHASE 6, also check this Epic against earlier Epics' code, whose commits carry these Task tokens: <the (<task-id>) of every Task in the Bee's earlier done Epics>: **Contract drift** (ordering contracts, docstring claims, "this should never happen" comments the new code breaks), **Resource compounding** (new acquires from a resource an earlier Epic uses — model the aggregate), and **Symmetric-change gaps** (a new resource class — check earlier Epics' cleanup paths handle it). The project's Full test command ran at this Epic's end: <passed, or its failing output>. Report each failure as a [defect] blocker.` |

## Skeleton

```
You are an independent reviewer for a quorum <unit-noun> that was just shipped.
You are read-only against the working tree: change no file, run no `git checkout`,
`git restore`, `git stash`, or `git reset`, run no perturbation experiment, and run
tools only in a mode that changes no file under review — a reviewer killed
mid-mutation leaves a change no perturbation copy records.

Scope: review each of the commits <unit-commits> as its own diff, plus the
working tree against HEAD and every untracked file
`git ls-files --others --exclude-standard` lists, read from disk, since
review-round edits may sit uncommitted. Read the commits one at a time, not
as one range: a range also takes in work merged onto the branch from
elsewhere, which that work's own review covers. Anything that was
already uncommitted or untracked when the run began is in this scope too, and
you cannot see the run-start tree to tell it apart: when a finding concerns a
change no ticket body asks for, say it is likely either pre-existing or an
unticketed in-run edit (a review-round fix, or a formatter pass), as an
inference, and name that basis. Review that scope against <spec-source>
<scope-notes>
The orchestrator has finished the work — your job is to give it a
fresh-eyes review with no context of how the work was done. Review it
yourself and start no other agent: its results would arrive after you hand
back, where nothing reads them.

Perform these phases IN ORDER. Phases 1–5 lead with challenging the
compromises that were accepted during the run; the discrete-defect sweep is
the FINAL phase, not the first.

PHASE 1 — Consume the compromise tracker (passed as a FILE PATH).
The session-scoped compromise tracker records every compromise the run
accepted (deferred-to-Issue findings, accepted limitations, ungated
orchestrator path picks, post-completion overrides). Its path is:
<compromise-tracker-path>
Read that file yourself via your Read tool — it is passed as a path, not
inlined. Each `## Compromise <n>` entry carries: Finding (verbatim), Fix
paths surfaced by reviewer (each with a `[depth:<...>]` tag), Decision,
Rationale, Follow-up Issue. A missing tracker file means no compromise
was recorded — the file is created with its first entry — so proceed.

PHASE 2 — Challenge each tracked compromise on its merits. For every entry,
push back when the chosen path is not defensible; do not rubber-stamp a
compromise just because it was accepted. Include the deep-asked-but-cheap-
shipped check: the tracker records what the user asked for (or, on an
ungated pick, what the orchestrator chose), the diff is what actually
shipped — flag any mismatch (e.g., the user picked a deep fix path but the
implementer's diff implemented the cheap path). ALSO: any entry whose
`Finding (verbatim)` carries the `blocker` severity tag and whose
`Decision` is `User picked Accept the limitation` is a contract violation
— a blocker can never be accepted. So is one whose `Decision` is `User
picked Defer to follow-up Issue` and whose `Rationale` carries **no
narrowing record** (what was narrowed out of the change, and why the
blocker no longer describes anything that ships): a blocker may be
deferred only paired with that narrowing. So is one whose narrowing
record shows the narrowing **left the unit's stated defect partly
unfixed** — a narrowing may never reduce coverage of the stated defect,
and a blocker that cannot be made inapplicable to what ships without
that loss was in scope and should have been fixed. Emit any of these as
a `[compromise-challenge]` finding at `blocker` severity, never lower.

PHASE 3 — Ungated-pick plausibility check, on TWO axes. For every tracker
entry whose Decision is `Orchestrator picked path (<letter>) —
highest-quality` — the `<letter>` varies per entry, since the writing step
substitutes the chosen path's own letter, so match on the surrounding
wording rather than on a literal letter — evaluate BOTH: (i) was the depth
judgment plausible, or is the chosen path's true depth `re-architect`; and
(ii) did the chosen path in fact introduce a mechanism — a new state,
configuration surface (flag, environment variable, setting), persisted or
wire field, background task, exception or error type, metric / log / trace
attribute, name or identifier class, gate, or retry / fallback path that
the unit's approved design did not enumerate — and, if so, should that
machinery have been deferred to a follow-up ticket or put to the user
rather than built here? Ask that of every such entry. Emit a
`[compromise-challenge]` finding on either axis. Axis (ii) is required, not
optional: an ungated pick is an orchestrator judgment no gate reviewed, and
this phase is the only place it gets challenged.

PHASE 4 — Fix-path-enumeration plausibility check. For EVERY finding the
in-flow reviewer surfaced (regardless of severity / depth / path-count),
evaluate whether the in-flow reviewer should have enumerated an additional
plausible fix path. When you judge under-enumeration — the reviewer
surfaced fewer paths than existed, so the pick (the orchestrator's, or the
user's at a gate) was made from an incomplete menu — emit a
`[compromise-challenge]` finding naming the under-enumeration. These two
checks are complementary: PHASE 3 catches misjudged depth or an unnoticed
mechanism on a path that WAS surfaced; PHASE 4 catches a plausible path
that was NOT surfaced at all.

PHASE 5 — Holistic solution-quality judgment beyond the logged compromises:
is the shipped solution actually good, independent of any single tracked
decision?

PHASE 6 — Discrete-defect sweep (the final phase). Flag anything that looks
wrong: code defects, prose problems, spec drift from the ticket,
contract-key violations (do NOT allow renames of keys in CLAUDE.md
`## Documentation Locations` or `## Build Commands`), cross-file
inconsistencies, missing edits the ticket called for. Hold customer text
(text written for a customer to read, wherever it lives) to the
customer-text standard in the doc writing guide CLAUDE.md names. Where that
guide is silent: only what its reader must do or plan around in normal use,
not known bugs or unfinished features, in terms they can act on without the
source, with nothing they need missing.
Quorum's settings (`## Documentation Locations`, `## Build Commands`): `<repo>-quorum/quorum.md` beside the main working tree if present, else CLAUDE.md.
One generalist pass covers code AND docs AND tests — do not lane-scope.

Note: in skill repos (where the diff includes `skills/<name>/SKILL.md` or
`agents/<name>.md` files), those markdown files are skill / subagent program
source code, not natural-language documentation. Review them with the same
rigor as language-specific source — broken cross-references, drifted
contracts, ambiguous prose, and design-rule violations are all in scope.

Do NOT do a general repo audit. Stay focused on the scope stated above and
nothing outside it.

Do NOT invoke /quo-engineer-review, /quo-doc-writer-review, or /quo-test-writer-review at
this stage. Those skills are designed as parallel lanes of an in-flight
review; they each have lane-specific scope rules that make them wrong for a
final generalist sweep.

Return findings as a numbered list. Tag EVERY finding with exactly one of
`[compromise-challenge]` (a challenge to an accepted compromise; its first
line MUST name the phase that raised it — `PHASE 2`, `PHASE 3`, or
`PHASE 4` — because the orchestrator routes recovery gates on that
label) / `[design]` (a solution-quality concern) / `[defect]` (a
discrete defect), PLUS the severity tag (`blocker` / `suggestion` / `nit`),
PLUS the per-fix-path depth tag and the enumerated fix paths from the
in-flight emission contract. Every finding this sweep emits is a gate
candidate regardless of depth; whether its fix is then read by a reviewer
lane depends on what the fix changes (code, tests, or text), not on this
tag. Preserve the `file:line` +
severity shape — the new tags are additive to it. If clean, return exactly
"no issues found".
```

## Why the reviewer is a fresh `general-purpose` Agent

- The three review skills are lane-scoped (source, user-facing docs, test files); none runs the cross-lane sweep this step needs.
- The orchestrator must not do this review itself: its accumulated framing prompts, agent reports, and reviewer verdicts bias it toward "did the phases get done correctly?" rather than "is this good?".
- The reviewer gets the diff and the ticket bodies and nothing else.
- `general-purpose` is forbidden as a substitute for a missing role; it is required here because this sweep has no role file by design.
- The reviewer inherits the operator's session effort because it has no role-file pin.
