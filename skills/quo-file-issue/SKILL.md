---
name: quo-file-issue
description: File a new issue ticket in the issues hive
argument-hint: "[<description> | <url> | --reference <url> | --from-github <url>]"
---

## Overview

Create a new issue ticket in the issues hive. The user describes the issue and this skill creates a well-structured ticket.

## House style: bundle related issues

When filing issues, **default to bundling related items into fewer tickets** rather than splitting them along human-triage lines. Quorum is optimized for agent work efficiency: per-ticket overhead — read scope, load context, write tests, commit — is the cost to minimize, not human-triage legibility.

Split into separate tickets only when:

- Issues are truly independent (no shared code paths, no shared tests, no shared mental model required to fix them)
- Different status / priority lifecycles are needed
- One genuinely blocks another and they need separate tracking

Don't split along categorical lines (e.g. "memory leak vs correctness vs doc fix") if the fixes touch the same module or can share a single pass through the code. A bundled ticket with clearly-labeled sub-findings inside the body is the right shape.

## Usage

The user can call this skill in several ways:

- `/quo-file-issue` — interactive: ask the user to describe the issue
- `/quo-file-issue Some description of the problem` — create directly from the description
- `/quo-file-issue <url>` — bare-URL shorthand for external-reference mode: routes to the same External-reference branch as `--reference <url>`. A positional token starting with `http://` or `https://` is auto-detected; URLs inside a quoted description string are not. Example: `/quo-file-issue https://github.com/owner/repo/issues/123`.
- `/quo-file-issue --reference <url>` — external-reference mode: file a thin Issue whose `reference_materials` points at an external resource (GitHub Issue, Linear ticket, internal bug tracker URL, Slack archive link, etc.) instead of capturing the spec content in the body. Symmetric with `/quo-plan-from-specs` on the planning side.
- `/quo-file-issue --from-github <url>` — friendlier alias for the GitHub Issues case (selects the same external-reference path as `--reference`).

## Preconditions

Before doing anything else, verify the host repo is configured for quorum. **Hard-fail** with the message `Run /quo-setup first.` (plus a one-line note about what is missing) if any of the following are absent. Quorum's settings (`## Documentation Locations`, `## Build Commands`): `<repo>-quorum/quorum.md` beside the main working tree if present, else CLAUDE.md.

- The Issues hive is colonized for this repo (`bees list-hives` must include a hive whose `normalized_name` is `issues`).
- CLAUDE.md contains a `## Documentation Locations` section.

## Steps

### Mode fork — in-conversation capture vs external-reference

A URL argument goes to the External-reference branch: a bare token beginning `http://` or `https://`, a URL after `--reference` or `--from-github`, or an inline `url:` payload. A URL inside a description stays part of the description. Everything else is in-conversation capture (Steps 1–3).

### 1. Gather issue information

When the conversation or the argument already carries substance about the issue (symptom, root cause, alternatives weighed), distill it into the Step 3a body instead of asking again. Err toward distilling: a draft the user corrects costs one reply, while re-asking what they already settled costs a repetition. Show the draft with `AskUserQuestion`: `Approve`, `Revise` (iterate in prose, then ask again) or `Cancel` (file nothing). Otherwise ask in prose what the issue is, or use the argument as the description.

### 2. Research the issue (optional)

When the description names code, read it. Check the open Issues for one that already covers this. On a clear duplicate, ask whether to file anyway, add it to the existing Issue, or stop.

### 3. Create the ticket

Compose the whole body, then create the ticket once with `--body-file`. An inline multi-line body with a `#` heading trips Claude Code's command-injection prompt.

#### 3a. Compose the body

The body is structured markdown with five **required** sections and three **optional** sections.

**Title guidelines:**
- Under 80 characters
- Starts with a verb or describes the symptom
- Include a spec-doc section reference if the issue ties to a documented requirement (use the actual doc name from CLAUDE.md "Documentation Locations")

**Body structure:**
```markdown
## Description
<What's wrong — the symptom or deviation from expected behavior>

## Current behavior
<What happens now>

## Expected behavior
<What should happen, with a spec-doc reference if applicable (use the doc paths from CLAUDE.md "Documentation Locations")>

## Impact
<Correctness, performance, or UX impact>

## Suggested fix
<Brief description of what needs to change, key files involved>

## Background and rationale
<OPTIONAL — why this is a bug, root causes ruled out, trade-offs; only when the analysis produced them>

## Decisions and rejected alternatives
<OPTIONAL — alternatives considered and why the suggested fix won, so the fixer doesn't re-litigate them>

## Doc divergence noted
<OPTIONAL — populated when the issue surfaces a doc claim that's wrong (or a doc gap); omitted otherwise. Plain prose pointing at the file/section that's wrong and what's wrong about it. Use the canonical doc paths from CLAUDE.md "Documentation Locations" — `Project requirements doc (PRD)`, `Internal architecture docs (SDD)`, and `Customer-facing docs` — as the pointers. `/quo-fix-issue`'s doc-writer pass consumes this section during fix execution; do NOT edit project docs from this skill.>
```

Omit an OPTIONAL section entirely when there is nothing for it: no stub, `N/A` or `TBD`.

#### 3c. Write the body to a temp file and run `bees create-ticket`

1. Pick a temp path under the namespaced workflow scratch dir: `/tmp/.quorum/bees-body-<short-suffix>.md` on POSIX, `$env:TEMP\.quorum\bees-body-<short-suffix>.md` on Windows. Create the `.quorum` subdir if it does not yet exist:

   ```bash
   # POSIX (bash / zsh):
   mkdir -p /tmp/.quorum
   ```

   ```powershell
   # Windows (PowerShell):
   New-Item -ItemType Directory -Force -Path "$env:TEMP\.quorum" | Out-Null
   ```
2. Use the `Write` tool to write the structured body — including any `## Doc divergence noted` section — to that path.
3. Create it with `bees create-ticket` as a top-level bee in the `issues` hive at status `open`, passing `--body-file <path>`.

### External-reference branch (reached when `--reference` / `--from-github` is set, or when the positional argument is a URL)

Steps 1–3 are skipped, except that sub-step D creates the ticket as 3c does; the branch rejoins at Step 4. The dedupe check (A) runs first.

#### A. Dedupe check against existing open Issues

A match is an open Issue (closed ones are fixed bugs) with any `reference_materials` value exactly equal to the URL.

##### A.1. Run the bees query

A freeform query can neither filter on nor report `reference_materials`, so the check takes two steps: list the open Issues, then read their `reference_materials` with `bees show-ticket`.

##### A.2. Disambiguate via `AskUserQuestion`

No match: continue to B. Otherwise ask with `AskUserQuestion`, showing each match's ID, title and status. The choices are `Use existing` (or `Use existing (b.<id>)` per match when there are several), `File new` (`action=created`) and `Cancel`. `Use existing` returns that ID with `action=reused-existing` and goes to Step 5; nothing was filed, so commit nothing.

##### A.3. Cancel exit hygiene

`Cancel` stops: it files, writes and commits nothing, and reports no filing.

#### B. Author a thin Issue body (2-3 sentences)

The body is flat: a first line `External reference: <source> <url>`, then a 2–3 sentence summary for human readers. Take it from the conversation, else from `WebFetch`, else ask the user in prose (not `AskUserQuestion`, which is multi-choice). `/quo-fix-issue`'s roles fetch the URL themselves, so the summary need not be complete. Add `## Doc divergence noted` only when the user or the conversation raises a divergence the source does not capture. Keep the title under 80 characters and name what the upstream issue is about.

#### C. Pick a resolver name (URL-pattern heuristic)

The resolver name written into `reference_materials` is selected by URL pattern matching. The names are labels quorum's own readers key on (`/quo-fix-issue`'s GitHub close-out reads `github-issue`); bees resolves none of them.

The pattern table:

| URL shape | Resolver name |
|---|---|
| `https://github.com/<owner>/<repo>/issues/<n>` (and similar GitHub Issue URLs) | `github-issue` |
| `https://linear.app/<workspace>/issue/<id>` (and similar Linear ticket URLs) | `linear-issue` |
| Anything else (Slack archive link, internal bug tracker, generic web page) | `url` |

The URL host and path determine the resolver name — match on host first, then path-shape. When in doubt, fall back to `url`.

#### D. Run `bees create-ticket` with `--reference-materials`

Create it as in Step 3c, adding `--reference-materials '[{"value":"<url>","resolver":"<resolver-name>"}]'`.

### 4. Commit the ticket

Stage the in-repo Issues hive with the bundled helper's `stage` mode. The helper prints the Issues hive's absolute path when it staged it, or nothing when the hive lives outside this repo. Run it as a single literal Bash call:

```bash
# POSIX (bash / zsh):
python3 "<this skill's base directory>/../quo-execute/scripts/hive_commit.py" stage --hive issues
```

```powershell
# Windows (PowerShell):
python "<this skill's base directory>\..\quo-execute\scripts\hive_commit.py" stage --hive issues
```

`hive_commit.py` ships with `/quo-execute`; resolve it from this skill's base directory, shown in the skill invocation header, as the snippets do.

When the helper prints a path, stage nothing else, then commit. **Do NOT `git add -A`** — other agents or processes may have in-flight changes in the working tree, and a blanket add would sweep them into this commit. The commit subject leads with the Issue title and appends the bare Issue ID once in trailing parentheses — `File issue: <title> (<issue-id>)`. Where the project has its own rules for commit messages, every commit message this skill writes follows them instead. Under those rules, when the subject this skill names for a commit carries a parenthesised ticket ID, its message also carries the trailer `Quorum-Ticket: (<that ID>)`, where `git log --grep` finds it.

If the Issues hive lives outside the repo, the helper emits nothing and nothing is committed in this repo; tell the user the ticket is stored outside it.

### 5. Report back

Two report shapes based on which path produced the result:

**Happy path — newly-filed Issue (`action=created`).** Show the user:
- The ticket ID
- The title
- A one-line summary of what was filed
- Whether the issue captured a doc-divergence observation (the `## Doc divergence noted` section in the body) so the user knows `/quo-fix-issue`'s doc-sync pass will consume it.
- If the issue was filed in external-reference mode (bare URL, `--reference`, or `--from-github`): the referenced URL and the resolver name written into `reference_materials` (see sub-step C for how the resolver name is selected from the URL pattern), so the user knows `/quo-fix-issue` will fetch upstream content rather than treat the body as the spec.

**Dedupe-reuse path — matched existing Issue (`action=reused-existing`).** When the External-reference branch's Sub-step A.2 disambiguation returned `Use existing` (single-match) or any `Use existing (b.<id>)` (multi-match), surface the reuse explicitly rather than the file-a-new-ticket bullet list. Show the user:
- A `Reusing existing Issue <id>` headline naming the matched ticket ID.
- The matched ticket's title and status (`open`).
- The dedupe match — i.e. the URL that matched the existing ticket's `reference_materials[*].value`, so the user can confirm the reuse decision was made against the right ticket.

Inline, this report is supplemental: the run continues at the caller's next step (see the hand-off guarantee below).

## Inline invocation via the Skill tool

This is the contract for callers that invoke this skill through the Skill tool, such as `/quo-fix-issue` resolving a URL argument.

### Input shape (caller → this skill)

The Skill-tool caller passes a single free-text `args` string carrying the URL as a positional `url:` field. Recommended shape (project-neutral; the angle-bracketed placeholder is filled by the caller at runtime):

```
url: <url>

summary:
<OPTIONAL — pre-distilled 2-3 sentence summary of the upstream source. When present, the External-reference branch's sub-step B's `WebFetch` is skipped and the supplied summary is used directly as the thin body's summary content.>
```

A `url:` payload routes like `--reference <url>`.

### Output shape (this skill → caller)

When the workflow completes, the skill returns to the caller a structured final assistant message naming at least:

- **`issue_ticket_id`** — the Issue ticket ID. On the freshly-filed path this is the ID returned by `bees create-ticket`. On the dedupe-reuse path (when the dedupe disambiguation gate's `Use existing` branch is taken), this is the matched existing ticket ID rather than a freshly-minted one.
- **`issue_status`** — `open` on success.
- **`action`** — exactly one of two values: `created` for a freshly-filed Issue, `reused-existing` when the dedupe path returned an existing ticket. The vocabulary is exactly `created` and `reused-existing` (lowercase, hyphenated).

### Behavioral guarantees

- **The structured return is a hand-off, not an exit.** Skill-tool dispatch runs in the caller's conversation, so control returns to the caller's next step, not to the user. Only the user-typed path ends at Step 5's report.
- **Gates still fire inline.** The caller never answers this skill's gates or prose questions for the user. When the caller's manifest names a decider session, they go to that decider under the caller's delegation contract.
