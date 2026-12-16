---
name: quo-status
description: Show the bees-driven SDLC workflow stages and current progress across all hives in this repo
---

# Quorum Status

Show the user where they are in the bees-driven SDLC workflow and what to do next.

## Workflow Stages

The stages are: setup (`/quo-setup`); plan (`/quo-plan`, or `/quo-plan-from-specs` from a finished PRD and SDD on disk); break down (`/quo-breakdown-epic`); execute (`/quo-execute`). Issues go through `/quo-file-issue` and `/quo-fix-issue` at any time.

## How to Determine Current State

Read the hives with `bees list-hives`, then use `bees execute-freeform-query` (see its `-h`) to get every Plan Bee, its Epics with status and dependencies, and every Issue.

## How to Report Status

### Spec Documents
Check if the repo has PRD/SDD documents (look at CLAUDE.md for paths, or check `docs/`). Quorum's settings (`## Documentation Locations`, `## Build Commands`): `<repo>-quorum/quorum.md` beside the main working tree if present, else CLAUDE.md.

### Output Format

```markdown
## Quorum Status

### Hives: [OK | Not configured]
### Specs: [Found at path | Not found]

### Plan Bees
| Bee | Title | Status | Epics |
|-----|-------|--------|-------|
| b.xxx | Title | ready | 3 done, 5 ready, 2 drafted |

### Epic Breakdown: [bee title]
| Epic | Title | Status | Blocked By | Next Action |
|------|-------|--------|------------|-------------|
| t1.xxx | ... | done | — | Done |
| t1.yyy | ... | ready | — | Ready for `/quo-execute` |
| t1.zzz | ... | drafted | — | Needs `/quo-breakdown-epic` |
| t1.aaa | ... | ready | t1.yyy (ready) | Blocked until t1.yyy is done |

### Issue Bees
| Bee | Title | Status |
|-----|-------|--------|
(or "No issues tracked")

### What's Next
[One clear sentence telling the user the recommended next action, e.g.:]
- "All Epics are broken down. Run `/quo-execute b.xxx` to start executing."
- "2 Epics still need to be broken down. Run `/quo-breakdown-epic` to continue."
- "All Epics are done. Merge or open a PR for the feature branch (or, if `/bees-worktree-rm` is installed, run it to merge the worktree branch)."
```

### What's Next

Recommend a next step for everything actionable, not only the first match, using `/quo-execute <bee-id>` and `/quo-fix-issue <issue-id>` for those two.
