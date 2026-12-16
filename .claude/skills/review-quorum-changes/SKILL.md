---
name: review-quorum-changes
description: Internal to the quorum repo, for contributors only (not shipped to quorum users). Reviews a proposed design, checkpoint or diff to quorum's skills, role files or helpers for over-prescription — procedure where a goal would do, and rules for failures nobody has seen — and returns the simplest version that still works. Run it on every design and every change before it goes to the operator.
---

# Review quorum changes for over-prescription

Quorum's skills keep growing the same way: someone imagines what could go wrong, and a sentence, a step or a mechanism appears to prevent it. Agents work out procedure well. What they need from skill text is the goal and its reason, plus the few things they can't work out alone. CLAUDE.md `## How skill prose is written` names those things: contracts, state that must survive a compaction, structural guards where prose has already failed, operator policy, and rules a real run earned. This review keeps everything else out.

Review the design, checkpoint or diff you're given, whether it's new text or a proposed mechanism. If you wrote it, have a fresh agent run this review: an author can't see their own additions as optional.

Ask of the whole change and of each piece:

1. **Why can't this be super simple?** Could one goal sentence replace it, of the kind "use that git repo to commit all of the artifacts when they are updated"? Would that wording really be too limited? If so, say what, concretely, it would get wrong.
2. **Is it telling the agent how, rather than what and why?** Per-site lists ("this skill commits here, that one doesn't"), steps, decision tables, a helper mode or a new field where an agent could decide for itself: these are heavy-handed. Find every example in the change, not just the first.
3. **Is it imagining a failure and prescribing for it?** Is a real run behind it, recorded somewhere, or only a prediction (often a reviewer's, added in a review round)? Would the failure announce itself, and would an agent recover from it unaided? If no run is behind it, or the failure is loud and recoverable, it goes.

Return:
- each finding, with the text quoted, which question it fails, and its replacement: a goal sentence, or a cut;
- what you kept that looks similar, with the kind that earns it;
- the simplest version of the whole change, and the word count it saves;
- what that simpler version would lose, if anything, stated plainly, so the operator can judge whether anything is missing.
