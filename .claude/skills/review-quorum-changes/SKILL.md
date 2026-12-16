---
name: review-quorum-changes
description: Internal to the quorum repo, for contributors only (not shipped to quorum users). Reviews a proposed design, checkpoint or diff to quorum's skills, role files or helpers for over-prescription — procedure where a goal would do, and rules for failures nobody has seen — and returns the simplest version that still works. Run it on every design and every change before it goes to the operator.
---

# Review quorum changes for over-prescription

Quorum's skills grow when someone, often a reviewer, imagines what could go wrong and adds text to prevent it. Each addition looks reasonable alone; together they make the skills long and rigid, because agents work out procedure well and follow over-specified text badly. Apply CLAUDE.md `## How skill prose is written` to what the change adds, leaning toward trusting the agent. If you wrote or accepted the change, have a fresh agent run this review: an author can't see their own additions as optional.

Ask of the whole change and of each piece:

1. **Why can't this be super simple?** Could one goal sentence replace it, of the kind "use that git repo to commit all of the artifacts when they are updated"? If that wording would really be too limited, say concretely what it would get wrong.
2. **Is it telling the agent how, rather than what and why?** Steps, decision tables, per-site lists, a helper mode or a new field the agent could decide for itself. Find every example in the change, not just the first.
3. **Is it imagining a failure and prescribing for it?** Name the real run behind it, recorded in a ticket, run report or commit. If you can't, the prescription goes; at most one goal sentence stays. "An agent might not recover" is itself a prediction, and you can never rule one out, so it is never a reason to keep: every run pays for a prescription, while the imagined failure may never happen.

Text kept without a run must be one of CLAUDE.md's kinds 1–4. These are also the usual escape hatches, so make each claim concrete: name the agent that reads the contract string, the loss the state survives, the run where the prose failed, the operator's words.

Nothing found is a good result. Don't trade one prescription for another.

Return:
- each finding: the text quoted, the question it fails, and its replacement (a goal sentence, or a cut);
- what you kept that looks similar, with the kind that earns it and its concrete claim;
- the simplest version of the whole change, and the words it saves;
- what that simpler version would lose, if anything, stated plainly, so the operator can judge whether anything is missing.
