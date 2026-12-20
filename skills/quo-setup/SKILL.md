---
name: quo-setup
description: Configure hives for quorum. Also configures the optional status-line context-usage gauge producer — pass the gauge-producer argument (or ask for producer configuration alone) to jump straight to that step.
argument-hint: "[--configure-gauge-producer]"
---

## Overview

Configure a repo for quorum. Sets up hives, writes a `## Documentation Locations` section and a `## Build Commands` section in CLAUDE.md, (optionally) bootstraps baseline PRD/SDD docs by exploring the existing codebase, and (optionally) wires the context-usage gauge producer into your status line. For someone else's project, it keeps all of this beside the repo instead.

**This skill is safe to re-run.** Each section detects existing configuration and only prompts where something is missing, stale, or you ask to change it.

## Valid configuration

The repo must have the following hives available and configured with these child tiers and valid status values:

### Issues Hive
Child tiers:
none

Status values:
- open — open issue
- done — completed

### Plans Hive
Child tiers:
- t1 — Epic / Epics
- t2 — Task / Tasks
- t3 — Subtask / Subtasks

Status values:
- drafted — not fully documented, not ready to work
- ready — fully documented, ready to work
- in_progress — actively being worked on
- done — completed

The Plans hive is a **top-level** hive.

### Specs Hive
Child tiers:
- t1 — Doc / Docs

Status values:
- drafted — not fully documented, not ready to work
- ready — fully documented, ready for use as a spec source

The Specs hive is a **top-level** hive.

## Instructions

`AskUserQuestion` is for choices only: it appends its own free-text slot, so never add an "Other" or "type your own" option, and ask for paths and other free text in prose.

### Direct invocation: producer configuration only

**Check this before doing anything else.** This entry point applies when either trigger holds:

- The invocation carries the gauge-producer argument (`--configure-gauge-producer`), **or**
- the request asks only for the gauge producer (nothing else about hives, docs, or build commands).

When either trigger applies, run `#### Scratch folder`, then go straight to `### Configure the context-usage gauge producer (optional)`, run it, report its outcome, and **stop**. Do **not** run the rest of Prerequisites, fast-path detection, hive configuration, Documentation Locations, the PRD/SDD bootstrap, Build Commands, or Next Steps — none of them.

This path needs neither bees nor a configured repo; it touches only the operator's user settings and the opt-out marker.

**Opt-out override (this path only).** Here an opt-out marker doesn't end the step: say the operator once chose to run unguarded, name the marker, and still offer the gate, since asking is the change of mind.

When neither trigger applies, ignore this section and continue to `### Prerequisites` as today.

### Prerequisites

#### bees CLI

Verify bees is available on PATH. The exact lookup command depends on the host shell:

```bash
# POSIX (bash / zsh — macOS, Linux, WSL):
which bees

# Windows (PowerShell):
Get-Command bees -ErrorAction SilentlyContinue

# Windows (cmd.exe):
where bees
```

If bees is not present, install it:

```bash
pipx install bees-md
```

If pipx is missing, install it with the platform's package manager or `python -m pip install --user pipx`.

bees-md requires Python 3.10+. After install, the bees binary lives under the user's local-binary directory: `~/.local/bin/bees` on POSIX, `%USERPROFILE%\.local\bin\bees.exe` (or wherever pipx put it) on Windows. Documentation: https://github.com/gabemahoney/bees

#### Scratch folder

Quorum writes scratch files only under `/tmp/.quorum/` (`%TEMP%\.quorum` on Windows). Confirm this session's shell can create and write into it. If not (a sandbox may not allow it), stop: tell the user how to allow it, and offer to add the allowance to their sandbox settings, which only they can approve, here.

### Fast-path detection (new-machine re-registration)

A clone on a new machine has the committed hive markers and CLAUDE.md sections but no registration in this machine's `~/.bees/config.json`, so bees sees no tickets. The fast path re-registers the hives and leaves CLAUDE.md alone.

#### Detect

Run the bundled detector script with the target repo's absolute path. The script lives at `<this skill's base directory>/scripts/detect_fast_path.py` (where "this skill" is `quo-setup` — see *Resolve bundled helper script paths* below for the runtime-resolution convention). Replace `<bees-setup-base-dir>` with the literal path from the skill invocation header:

```bash
# POSIX (bash / zsh):
python3 "<bees-setup-base-dir>/scripts/detect_fast_path.py" --repo-root "$(pwd)"
```

```powershell
# Windows (PowerShell):
python "<bees-setup-base-dir>\scripts\detect_fast_path.py" --repo-root "$((Get-Location).Path)"
```

Take the fast path only when `fast_path_eligible` is true. If `fast_path_eligible` is **false**, fall through to the slow path starting at *Someone else's project*.

#### Diagnose

Tell the user the repo was set up on another machine and you'll re-register its hives without touching CLAUDE.md.

#### Re-register each on-disk hive

Re-register each hive in `on_disk_hives` from its own committed marker: `bees colonize-hive` takes the hive's name, tiers and status values from the marker when none are passed, so run it with the hive's path and `--scope "<repo-root>/**"` and without `--name`, which would overwrite the marker's display name. `colonize-hive` does drop the marker's `allowed_resolvers` and `description`, from both the marker and this machine's registration, which is where bees enforces resolvers; pass any the marker has.

Then validate the canonical hives as `#### Create or validate` does for a hive that exists, so the user decides any change to a marker that lacks or differs from `## Valid configuration`.

#### Offer the context-usage gauge producer

Then offer the gauge producer as `### Configure the context-usage gauge producer (optional)` does, skip rules included: the status-line setting is per-machine too, and it touches no CLAUDE.md.

#### Confirm and exit

Print: `"Re-registered N hives. You're ready to go."` (where N is the count of hives processed above) — and when the producer step above actually ran, append its outcome to that line (configured, refreshed, already current, or declined). Then use `AskUserQuestion`:

> "Setup complete. The fast path skipped the full walk-through because your repo was already configured. Anything else?"
>
> Options:
> 1. **Exit now (Recommended)** — most users on a new machine want exactly this.
> 2. **Continue with the full setup walk anyway** — escape hatch for users who actually want to reconfigure CLAUDE.md sections, hive paths, build commands, etc. Falls through to *Resolve bundled helper script paths* below.

If option 1: stop.

If option 2: continue with the existing slow path starting at *Resolve bundled helper script paths*.

### Someone else's project

Ask first on a slow-path run, unless CLAUDE.md already carries quorum's keys or `<repo>-quorum/quorum.md` exists beside the repo's main working tree: ask with `AskUserQuestion` whether this project uses quorum or is someone else's project, options **This project uses quorum**, which continues setup as written below, and **Someone else's project**. For someone else's project, or when that `quorum.md` already exists, follow `<this skill's base directory>/references/someone-elses-project.md` where it replaces the steps below.

### Resolve bundled helper script paths

Bundled scripts resolve from this skill's base directory in the invocation header; nothing about them is written to CLAUDE.md.

If CLAUDE.md still carries a `## Skill Paths` section, delete it with the Edit tool.

### Hive Configuration

Run bees commands from inside the target repo, except `colonize-hive` for a hive outside it: bees checks a new hive's path against the current directory, `--scope` notwithstanding, so run that from a directory containing the path, such as the repo's parent.

#### Scope requirement

When calling `bees colonize-hive`, **always pass an explicit scope** specific to the target project: bees refuses a hive name already registered in an overlapping scope (`cross_scope_hive_conflict`), such as the project's own hives at an enclosing scope.

Pick the narrowest scope glob that covers the entire project directory tree — typically the project root with a trailing `/**`.

#### Create or validate

The canonical hive set for quorum is three top-level hives: **Issues hive**, **Plans hive**, and **Specs hive**. All three are required.

Check for the existence of all three hives using `bees list-hives` and validate their configs with `bees get-types` and `bees get-status-values`.

If any hives are missing:
- **Use `AskUserQuestion` to ask which location strategy to use** for the missing hive(s). Offer two options:
  - **In-repo** — `<repo>/.bees/issues`, `<repo>/.bees/plans`, and `<repo>/.bees/specs`. Versions tickets alongside code; survives machine moves.
  - **Sibling-to-repo** — `<project-parent>/<repo>-issues`, `<project-parent>/<repo>-plans`, and `<project-parent>/<repo>-specs`. Right when hives should be gitignored or stay per-machine.

  Ask once for all missing hives.
- Colonize each missing hive at the chosen path with the repo scope and the tiers and status values `## Valid configuration` lists (`bees colonize-hive -h`).

If a hive exists:
- Validate its child tiers and status values against the contracts in `## Valid configuration` above.
- If they differ, ask user if you may change them.

### The project's stack

The generated guides and the Build Commands suggestions both fit the project's stack, so settle it here, before either. Read it from the repo: CLAUDE.md, any existing guides and SDD, manifests and build files. If the repo holds several stacks, ask which one the workflow targets. Talk through what the files don't show of its language, build system, test framework, linter, and conventions with the user, in prose rather than `AskUserQuestion`, because this is a discussion, not a pick from a list. In a new or nearly empty repo they show none of it, so start from what the project is for. Answer their questions and recommend when they are unsure; the choice is theirs.

### Documentation Locations

After hives are configured, set up the `## Documentation Locations` section in CLAUDE.md.

**First, detect existing configuration.** Read the project's CLAUDE.md (create it if it doesn't exist). If a `## Documentation Locations` section already exists, parse the current values for each of the seven doc types below. For each row that's already set, **show the current value to the user and ask whether to keep or change it** — do not blindly re-prompt for paths that are already configured. Only prompt fully for rows that are missing or that the user opts to change.

If the section is absent, offer to configure it now or skip, saying quorum's agents read these docs as their source of truth.

Walk the seven doc types in the section template below one at a time (batching is fine if each gets its own answer): for each, ask with `AskUserQuestion` whether the user has one (then collect its path in prose), wants it generated (the four guides only, below), or skips it. Never generate the PRD or SDD here; a skipped one goes to the bootstrap below. Offer `README.md` for customer-facing docs.

#### Generating docs

Generate each requested doc for the stack settled in `### The project's stack`:

- **Engineering best practices** (`docs/engineering-best-practices.md`) — coding standards, error handling conventions, module/package boundary rules, async/concurrency patterns, type design, API conventions, observability, storage patterns, security, code style, and dependency management. Ground every recommendation in the project's actual stack (e.g., for a Rust/tonic/tokio project: thiserror for errors, tracing for observability, dashmap for concurrency, clippy/fmt for style). Always include file and function size limits fitted to the stack, with their reason: a file small enough for an agent to read and change whole. Name the check that guards them on growth: the stack's linter rule, run by the `Lint` command, where the linter has one, and otherwise a small test run by `Full test`. Whenever you write or derive an engineering guide, here or for someone else's project, include the comments section `<this skill's base directory>/references/engineering-guide-comments.md` describes.

- **Test writing guide** (`docs/test-writing-guide.md`) — test organization (unit vs integration), naming conventions, async test patterns, integration test isolation strategies, mocking approach (prefer hand-written trait mocks over frameworks where applicable), test data construction, assertion patterns, property-based testing, and what not to test.

- **Test review guide** (`docs/test-review-guide.md`) — checklist format covering: correctness (behavior not implementation), isolation (no cross-test dependencies), coverage (happy path + error paths + boundaries), robustness (no sleeps for sync, timeouts on hangs), readability (arrange-act-assert, named constants), performance, and anti-patterns to flag.

- **Doc writing guide** (`docs/doc-writing-guide.md`) — inline doc conventions (e.g., rustdoc, JSDoc, godoc), who reads the customer-facing docs and the standard their text meets, when to update architecture docs vs customer docs (the SDD takes no per-feature or per-change sections), writing style (active voice, direct, code over prose), project-specific terminology to use consistently, formatting rules, and what not to document.

Each guide should be comprehensive but practical — opinionated defaults, not exhaustive references. Use the project's own technology choices as concrete examples throughout.

After generating, have one fresh agent, given the agreed stack, review the guides and return its findings as its report, not by message. Fix what holds up, then ask the user to review the guides and confirm before proceeding.

#### Writing the CLAUDE.md section

Write or update a `## Documentation Locations` section in the project's CLAUDE.md with the provided paths, using this format:

```markdown
## Documentation Locations

- **Project requirements doc (PRD)**: <path>
- **Internal architecture docs (SDD)**: <path>
- **Customer-facing docs**: <path>
- **Engineering best practices**: <path>
- **Test writing guide**: <path>
- **Test review guide**: <path>
- **Doc writing guide**: <path>
```

Setup writes guides, not project code, so when it generated the engineering guide, file an Issue with `/quo-file-issue`, which needs this section, to build the guard its size limits name.

### Bootstrap PRD/SDD from existing codebase (optional)

This subsection runs **only if** the PRD or SDD (or both) were skipped during the Documentation Locations walkthrough above (or are still missing on a re-run). If both are already configured and present on disk, skip this subsection entirely.

Tell the user these docs are mainly for quorum's agents, which read them to catch spec drift and stay consistent across features.

Then offer three options via AskUserQuestion:

1. **Bootstrap baseline docs now** *(recommended for established projects with existing code)* — I'll explore your codebase, ask you a few short questions about the project's purpose, and produce starter `docs/prd.md` and `docs/sdd.md`.
2. **Defer** — re-running `/quo-setup` offers the bootstrap again once there is code to describe; meanwhile `/quo-plan` keeps each feature's PRD and SDD as tickets. Best for greenfield projects with little or no code yet.
3. **Skip permanently — body-as-spec** — I won't create any docs. Each feature's spec lives in its Spec Bee (from `/quo-plan`), and each Issue Bee body is the spec for that issue. Works for one-off features or throwaway projects, but does not accumulate a project-level spec across features.

#### Detect repo state before showing the question

If the repo has code to describe, recommend bootstrapping; on a **near-greenfield** repo (empty repo, hello-world only, no real source) skip the bootstrap question entirely. Tell the user: "This looks like a new/empty project, so there is no code to bootstrap docs from. Re-run `/quo-setup` once there is; meanwhile `/quo-plan` keeps each feature's PRD and SDD as tickets." Skip ahead to Build Commands.

#### If the user picks option 1 (Bootstrap)

##### Step A: Explore the codebase

Read enough of the project (its docs, layout, manifests, entry point and core modules, CI) to capture its stack, deployment model, components, dependencies and conventions without inventing any.

##### Step B: Ask the user the questions code can't answer

The codebase tells you *what* and *how*; it doesn't tell you *why* or *for whom*. Ask the choice questions in one `AskUserQuestion` and the open ones as a numbered prose list in one message.

**Multiple-choice questions:**

- **Primary audience:** End users (consumer-facing) / Developers (dev tool or library) / Internal team (internal tool) / Mixed audience
- **Deployment model:** CLI tool / Web service or API / Library or SDK / Desktop app / Mobile app / Browser extension
- **Maturity:** Production-shipping / Active maintenance / Early-stage prototype / Research or experiment
- **Project type:** Open-source / Proprietary product / Internal-only tool / Side project

**Open-ended questions** (≤ 2-3 sentences each is ideal):

1. "In one or two sentences, what does this project do for its users? (the elevator pitch)"
2. "What's the main reason this project exists — what problem is it solving?"
3. "Are there explicit non-goals — things this project *deliberately* doesn't try to do? (Skip if none come to mind.)"
4. "What's one observable behavior you'd point at to say 'this project is working correctly'? (Becomes a baseline acceptance criterion.)"

##### Step C: Generate the seed docs

Write `docs/prd.md` with this skeleton, filling in from the answers (Step B) and the codebase exploration (Step A):

```markdown
# <Project name> — Product Requirements

## Existing scope

<One-paragraph elevator pitch from Step B's "what does it do" + audience and
deployment model from MC. Synthesize so it reads like a single coherent
project description, not a bulleted list of answers.>

## Why

<From Step B's "why does this project exist". 1-2 paragraphs.>

## Out of scope

<From Step B's non-goals, or "(none specified at bootstrap)" if user
skipped.>

## Acceptance criteria (project-level)

<From Step B's "observable behavior". Phrased as a measurable check the
user could perform.>
```

Write `docs/sdd.md` with this skeleton, filling in from Step A (codebase exploration), populating as much as the codebase reveals:

```markdown
# <Project name> — Software Design

## Tech stack

<Languages, frameworks, key libraries — pulled from manifest files.>

## Architecture overview

<2-3 paragraphs describing the major components and how they interact.
Drawn from top-level directory structure + entry point + a couple of
core modules.>

## Key components

<Bulleted list, one per major module/package/directory. One sentence each
describing what it does.>

## External dependencies

<Storage, queues, external services, auth providers — anything observable
in the code.>

## Deployment

<From Dockerfile, CI config, README install instructions. If not detectable,
mark as "(not yet documented)".>
```

##### Step D: Show drafts and apply

Show both files to the user before writing. Use `AskUserQuestion`: "Here are the bootstrap docs I'd write. Apply them as-is, edit before applying, or cancel the bootstrap?"

If applied, write the files to disk and update the `## Documentation Locations` section in CLAUDE.md so the PRD and SDD rows point at the new files.

##### Step E: Tell the user how the docs grow from here

After the bootstrap completes, leave the user with this note:

> The docs you just bootstrapped are starter content. As you use the workflow, the Doc Writer in `/quo-execute` and `/quo-fix-issue` keeps both true to what each change built, adding to `docs/sdd.md` the rules and decisions a change makes and to `docs/prd.md` the goals, non-goals, targets, and promises it changes, never a section per feature. `/quo-plan` keeps each feature's own PRD and SDD as tickets.

#### If the user picks option 2 (Defer)

Don't bootstrap. Continue to Build Commands. Make sure CLAUDE.md `## Documentation Locations` has empty values for PRD and Internal architecture docs (so a later `/quo-setup` run detects the missing docs and re-offers the bootstrap).

#### If the user picks option 3 (Skip permanently — body-as-spec)

Don't bootstrap. Continue to Build Commands. Same CLAUDE.md state as Defer.

### Build Commands

After Documentation Locations is set, walk the user through the project's build/test/format/lint commands. Quorum's downstream skills (`quo-execute`, `quo-fix-issue`) read these commands from CLAUDE.md instead of hardcoding language-specific tooling, so the workflow works on Rust, Node, Python, Go, and other stacks without per-skill editing.

Show any commands already set and change only those the user asks to, or that are missing.

**This section is required.** Unlike Documentation Locations, the user cannot skip the Build Commands walkthrough on first-time setup. Auto-detection alone is unsafe on polyglot projects, monorepos, and projects with custom build systems (Bazel, Buck, Nx, etc.) — silently running the wrong commands would mask real failures. The walkthrough must complete before setup is considered complete.

#### Walk through each command slot

Use `AskUserQuestion` once per command slot, recommending the command that the stack settled in `### The project's stack` conventionally uses. Walk all five slots in order:

1. **Compile/type-check** — recommended: <suggested>. Options: "Use the recommended default" / "I'll provide a custom command" / (for interpreted languages with no static type-checker) "This project has no type-check step — leave empty".
2. **Format** — recommended: <suggested>. Options: "Use the recommended default" / "I'll provide a custom command".
3. **Lint** — recommended: <suggested>. Options: "Use the recommended default" / "I'll provide a custom command".
4. **Narrow test** (single file or package) — recommended: <suggested>. Options: "Use the recommended default" / "I'll provide a custom command".
5. **Full test** (whole suite) — recommended: <suggested>. Options: "Use the recommended default" / "I'll provide a custom command".

Only Compile/type-check may be empty; downstream skills hard-fail without the other four.

#### Writing the CLAUDE.md section

Write or update a `## Build Commands` section in the project's CLAUDE.md, using this exact format:

```markdown
## Build Commands

- **Compile/type-check**: <command>
- **Format**: <command>
- **Lint**: <command>
- **Narrow test**: <command>
- **Full test**: <command>
```

The bullet keys (`Compile/type-check`, `Format`, `Lint`, `Narrow test`, `Full test`) are a contract — downstream skills look up commands by these exact strings. Do not rename them.

### Configure the context-usage gauge producer (optional)

Claude Code reports context usage only to the status-line command; this optional step wires in a bundled producer that republishes it so the workflow can warn before a boundary lands nearly full. Declining changes nothing else.

#### Detect first

Before any prompt, inspect the current status-line configuration. The producer and inspector both live in the bundled helper at `<this skill's base directory>/scripts/context_gauge.py` (where "this skill" is `quo-setup`). Replace `<bees-setup-base-dir>` with the literal path from the skill invocation header:

```bash
# POSIX (bash / zsh):
python3 "<bees-setup-base-dir>/scripts/context_gauge.py" inspect-statusline --repo-root "$(pwd)"
```

```powershell
# Windows (PowerShell):
python "<bees-setup-base-dir>\scripts\context_gauge.py" inspect-statusline --repo-root "$((Get-Location).Path)"
```

The inspector writes nothing and creates no file; it emits one JSON object to stdout.

`producer_state` is one of `absent` (no status line configured), `direct` (this producer, no wrapped command), `wrapped` (this producer wrapping an operator command), `other-install` (a different copy of this producer), or `foreign` (an unrelated status line). `producer_current` is true only when `producer_state` is `direct` or `wrapped` **and** the installed command is already byte-identical to what would be composed now; a moved or upgraded interpreter flips it false while the state stays `direct`/`wrapped`. Each entry of `higher_precedence_sources` is a `{"scope", "path", "reason"}` object naming a settings source that outranks the user-level status line.

#### Skip rules — evaluate these before any prompt, in this order (the order is load-bearing)

1. **Opt-out marker first.** When `opt_out_marker_present` is true, say nothing at all and move on — no prompt, no writes, no announcement. This short-circuits the WHOLE step, including the refresh branch below: an operator who chose "run unguarded — don't ask again" gets silence even when a stale producer configuration is detected. The direct-invocation entry point overrides this.

2. **Already-configured-and-current second.** When `producer_state` is `direct` or `wrapped` AND `producer_current` is true, print one line — `The context-usage gauge producer is already configured.` — and move on with no question. Configured but not current: refresh it without a gate — say so, name any higher-precedence sources that may outrank it, run `install-statusline`, and report as *Act* says — unless that would move it to an older Python; then leave it and suggest the operator update their default Python.

#### The gate

Otherwise, offer the choice.

When `higher_precedence_sources` is non-empty, name them in the question and say a user-level write may not take effect, without recommending it; where one names `allowManagedHooksOnly` or `disableAllHooks`, lead with the gauge-file contract in the customer-facing docs.

Then fire `AskUserQuestion` with exactly three options.

1. **Configure it (recommended — only when no higher-precedence source was detected)** — wire the producer into your status line. When `producer_state` is `foreign`, the label must say the existing status line will be preserved and the gauge added alongside it, and the question text must quote the operator's current `status_line_command` back to them so they can see exactly what will be wrapped. When `producer_state` is `other-install`, the question must state that an existing gauge producer at a different path was found, that it will be repointed at this install, and that any display already wrapped inside it is preserved rather than nested.
2. **Not now** — write nothing of any kind. The offer is made again on a future setup run.
3. **Run unguarded — don't ask again** — write the persistent opt-out marker (below).

#### Act

**If the operator picks "Configure it"** (or on the refresh branch above), run the installer as one literal command:

```bash
# POSIX (bash / zsh):
python3 "<bees-setup-base-dir>/scripts/context_gauge.py" install-statusline --repo-root "$(pwd)"
```

```powershell
# Windows (PowerShell):
python "<bees-setup-base-dir>\scripts\context_gauge.py" install-statusline --repo-root "$((Get-Location).Path)"
```

The installer wraps rather than replaces — an existing status line is preserved, and a re-run never nests one wrapper inside another. Tell the operator the installer's self-check runs the new command, and so their wrapped status line, once.

The installer emits one summary JSON object.

Report to the operator: the `action` (`installed`, `wrapped`, `repointed`, or `already-configured`); the `previous_command`, echoed back **verbatim** when it is non-null, with the note that this echo is the only record of their prior configuration (a manual restore is possible from it); and the self-check outcome. If `self_check.verified` is false, tell the operator the setting was written but the command did not produce a reading when exercised, quote `self_check.detail`, and warn that the status line may come up blank — do NOT present the install as complete.

**If the operator picks "Run unguarded — don't ask again",** write the opt-out marker as one literal command:

```bash
# POSIX (bash / zsh):
python3 "<bees-setup-base-dir>/scripts/context_gauge.py" write-opt-out
```

```powershell
# Windows (PowerShell):
python "<bees-setup-base-dir>\scripts\context_gauge.py" write-opt-out
```

**If the operator picks "Not now",** write nothing and continue to the next section.

#### After configuring: two caveats

**Activation is next-session.** Status-line configuration is picked up when a session starts, so treat the producer as active from the **next** session — the run in progress must not be assumed guarded, because it began before the setting existed.

**Pinned environments may outrank a user-level write.** Say that settings the inspector can't see (a command-line settings file, organization or MDM policy) can still outrank this write, and point at the gauge-file contract in the customer-facing docs for such environments.

#### What the opt-out marker means

The opt-out marker lives at `<tempdir>/.quorum/context-guard-opt-out` (on POSIX, `/tmp/.quorum/context-guard-opt-out`; on Windows, `%TEMP%\.quorum\context-guard-opt-out`). Its existence silences only this step's automatic offer. The orchestrators do not read it: with no reading published they continue unguarded either way, and a genuine over-threshold reading still stops them. To re-enable the offer, remove that file — there is no command to undo the opt-out, by design; just delete the named file.

#### Troubleshooting

If the status line is blank or the workflow has no reading, re-run the inspector: a producer that isn't current means re-offering this step.

### Next Steps

On a new or nearly empty repo, write a starter README and a `.gitignore` suited to the agreed stack, each only where none exists, since every repo needs both.

If setup wrote anything into the repo, name those files and offer to commit exactly them, adding any in-repo hive's untracked `.hive/` marker, never a tracked marker: a clone re-registers its hives only from committed markers, and quorum's later commits never stage them. Never `git add -A`, never push.

Tell the user quorum is ready.

Use `AskUserQuestion` to ask whether the user already has finalized PRD and SDD documents, then recommend:

- **Yes** → `/quo-plan-from-specs <path-to-PRD> <path-to-SDD>`, for when scope and design are settled. If the docs describe multiple features, use `--feature "<title>"` to scope to one — bare `/quo-plan-from-specs <PRD> <SDD>` assumes a single-feature spec and will hard-fail on cumulative docs.
- **No, or starting from an idea** → `/quo-plan [optional one-line description]`, which discovers the scope interactively and writes the specs as tickets.

Suggest a fresh session, since setup may have used much of this one's context.
