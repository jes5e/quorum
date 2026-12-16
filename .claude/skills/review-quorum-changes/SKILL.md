---
name: review-quorum-changes
description: Internal to the quorum repo, for contributors only (not shipped to quorum users). Reviews a proposed design, checkpoint or diff to quorum's skills, role files or helpers for over-prescription — procedure where a goal would do, and rules for failures nobody has seen — and returns the simplest version that still works. Run it on every design and every change before it goes to the operator.
---

# Review quorum changes for over-prescription

Quorum's skills keep growing the same way: someone imagines what could go wrong, often a reviewer in a review round, and a sentence, a step or a mechanism appears to prevent it. Each one looks reasonable alone. Together they make the skills long, rigid and worse, because agents work out procedure well and follow over-specified text badly. CLAUDE.md `## How skill prose is written` defines what earns skill text. This review applies it to what the change adds, and leans toward trusting the agent.

Review the design, checkpoint or diff you're given, whether it's new text or a proposed mechanism. If you wrote it or accepted it earlier, have a fresh agent run this review: an author can't see their own additions as optional.

Ask of the whole change and of each piece:

1. **Why can't this be super simple?** Could one goal sentence replace it, of the kind "use that git repo to commit all of the artifacts when they are updated"? If that wording would really be too limited, say concretely what it would get wrong.
2. **Is it telling the agent how, rather than what and why?** Per-site lists ("this skill commits here, that one doesn't"), steps, decision tables, a helper mode or a new field where an agent could decide for itself: these are heavy-handed. Find every example in the change, not just the first.
3. **Is it imagining a failure and prescribing for it?** Name the real run behind it, recorded in a ticket, run report or commit. If you can't, the prescription goes; at most one goal sentence stays. "An agent might not recover" is itself a prediction, and you can never rule one out, so it is never a reason to keep. The doubt runs the other way: every run pays for a prescription, and an agent may misapply it, while the imagined failure may never happen; if it does, that run earns the rule.

Text kept without a run is only CLAUDE.md's kinds 1–4: a contract, state that must survive a compaction, a structural guard where prose already failed, or operator policy. These are also the usual escape hatches, so make each claim concrete: name the agent that reads the contract string, the loss the state survives, the run where the prose failed, the operator's words.

Nothing found is a good result. Don't trade one prescription for another.

Return:
- each finding: the text quoted, the question it fails, and its replacement (a goal sentence, or a cut);
- what you kept that looks similar, with the kind that earns it and its concrete claim;
- the simplest version of the whole change, and the words it saves;
- what that simpler version would lose, if anything, stated plainly, so the operator can judge whether anything is missing.
