# Setting quorum up on someone else's project

`/quo-setup` follows this file when the operator answers **Someone else's project**, or when `<repo>-quorum/quorum.md` already exists. It replaces the setup steps that write the project's CLAUDE.md or docs, walk the settings key by key, or ask where the hives go; the other steps run as written, with `quorum.md` wherever they mean the settings in CLAUDE.md.

Nothing of quorum's enters the repo, and setup never edits the project's files: its CLAUDE.md and other instructions stay its own, and quorum's agents follow them as any contributor would. Quorum keeps everything in `<repo>-quorum/` beside the repo's main working tree, a git repository of its own:
- `quorum.md`: setup's `## Documentation Locations` and `## Build Commands` sections, with every path relative to the repo's root, as in CLAUDE.md, so quorum's own docs are `../<repo>-quorum/docs/…` and the file holds no machine's paths. Its first lines say that this folder is a git repository of quorum's own files: commit all of them whenever quorum updates them, with a subject naming the ticket, and never push.
- The `issues`, `plans` and `specs` hives.
- `docs/`: quorum's PRD, SDD and any guides setup writes. No guard Issue is filed.

What is already there, as in a clone of the operator's own remote, is kept: hives are registered from their markers, and `quorum.md`'s values and the docs are confirmed, not derived again.

Fill the settings with what the project itself uses: its own rules for writing code, tests and docs, and its own build, format, lint and test commands, wherever it keeps them. Confirm what you found with the operator, showing where each value came from.

Where the project has no guide for a key, derive one from its code, tests and docs: keep its sound conventions, and bring well-established good practice where its habits are poor, with the balance a good engineer keeps when contributing to someone else's project. The PRD and SDD are quorum's private notes on what the project does and how it is built, derived from its code and docs.
