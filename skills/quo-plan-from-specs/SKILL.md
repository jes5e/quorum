---
name: quo-plan-from-specs
description: Read a PRD and SDD from disk and create a Plan Bee with Epics in the Plans hive. Defaults to single-feature mode; pass --feature "<title>" to scope a single `### Feature: <title>` subsection inside a cumulative PRD/SDD. Without --feature, hard-fails on multi-feature docs.
argument-hint: "<prd-path> <sdd-path> [--feature \"<title>\"]"
---

# PRD + SDD to Plan

Turn a PRD and SDD already on disk into a Plan Bee with Epics for `/quo-breakdown-epic`; never author or edit the docs.

## Input

`--feature` scopes the run to one `### Feature: <title>` subsection present in both docs.

Ask in prose for a missing path; both must exist before you go on.

## Workflow

### Setup

**Preconditions** — hard-fail with `Run /quo-setup first.` (plus a one-line note about what is missing) if any of the following are absent. Quorum's settings (`## Documentation Locations`, `## Build Commands`): `<repo>-quorum/quorum.md` beside the main working tree if present, else CLAUDE.md.

- The Plans hive is colonized for this repo (`bees list-hives` must include a hive whose `normalized_name` is `plans`).
- CLAUDE.md contains a `## Documentation Locations` section.

### 1. Read PRD and SDD

Branch on whether the caller passed `--feature "<title>"`.

#### 1a — `--feature` NOT provided (default, single-feature mode)

- Read both documents in full.
- **Multi-feature guard.** This skill plans a single feature when invoked without `--feature`. If either document contains more than one `### Feature: <title>` subsection, hard-fail with:

  ```
  Multiple `### Feature:` subsections detected in <path>.
  /quo-plan-from-specs assumes the PRD/SDD describe a single feature.
  To plan one feature inside a cumulative PRD/SDD, pass
  --feature "<title>" to scope this run to one `### Feature:` subsection.
  ```

  Name the offending file and stop.

  Count `### Feature: <title>` headings that carry a title.

#### 1b — `--feature "<title>"` provided (scoped mode)

The user has explicitly disambiguated which feature they want, so the multi-feature guard does NOT apply — the docs are expected to be cumulative.

- Read both PRD and SDD documents in full from disk.
- Match the heading `### Feature: <title>` exactly, case-sensitive, ignoring whitespace around the title, as the downstream resolver does.
- **Both docs must contain the heading.** If the trimmed title is not found as a `### Feature: <title>` heading in **either** document, hard-fail with:

  ```
  Feature subsection "<title>" not found in <path>.
  /quo-plan-from-specs --feature requires the heading
  `### Feature: <title>` to be present in BOTH the PRD and the SDD.
  ```

  Name each doc that lacks it.
- Plan from the subsection alone: from its heading to the next `### Feature: ` heading or end of file, the extent downstream skills read through the marker.

#### 1c — common to both modes

- Extract features, requirements, acceptance criteria, and constraints from the (possibly scoped) doc content.
- Look in the repo and read any architectural documents referenced in `CLAUDE.md` under "Documentation Locations" to understand existing design constraints.
- Before decomposition, align on the outcome. If you cannot clearly state what changes for the user or system when the work is complete, stop and surface questions to the user rather than guessing.
  - From the PRD: user or customer outcome, business goal or KPI, scope and constraints.
  - From the SDD: non-negotiable requirements (security, latency, availability), architectural boundaries, external dependencies.

### 2. Create the Plan Bee

Goal: Create one top-level Bee ticket in the Plans hive to track the work.

- Body contains a brief summary of the goal and scope (2-3 sentences max).
- Do **not** dump the PRD or SDD content into the body — they are accessible via `reference_materials`.
- **If `--feature "<title>"` was used in Step 1**, append a single line to the Plan Bee body of the form:

  ```
  Scoped to `### Feature: <title>` from <prd path> and <sdd path>.
  ```

  Use the trimmed title and the same path form as `reference_materials`.

**Setting `reference_materials`:**

The reference_materials value must be a JSON array of one dict per file, each with a single `value` key holding the path. Keep the path form the caller gave; a relative path is relative to the repo root, as the downstream resolver reads it. Pass the paths in PRD-then-SDD order:

```
[{"value": "<path to PRD>"}, {"value": "<path to SDD>"}]
```

With `--feature`, `reference_materials` still names the full docs; the marker narrows them.

### 3. Break Plan Bee down into Epics

Decompose so that:

- every Epic leaves the codebase green, with all existing tests passing;
- each Epic is one coherent user- or system-visible outcome, sliced vertically by capability, never a layer (no "API Epic"); pure refactors may be foundational Epics but go vertical as soon as possible;
- testing and documentation fold into the Epic whose work they cover, never a separate Epic;
- no chain of Epics leaves an untestable intermediate state, and no Epic mixes a pervasive refactor with feature work;
- acceptance criteria name what the user interacts with and how they check it, or how the agent demonstrates it ("Server starts on http://localhost:8000", not "Server is available");
- Epics are as small as a single coherent outcome allows; one Epic is fine for a small feature.

#### Present All Epics for User Review
When all Epics are complete, present them to the user for final review.
- Output as markdown: title, description, dependencies for each Epic
- **Use AskUserQuestion tool** to ask: proceed with creation, modify Epics, or cancel
- **Wait for approval.** Allow modifications if requested.

### 4. Create Shell Epics in Plan Bee

#### Creating Epics with the bees CLI

Create each Epic as a `t1` child of the Plan Bee.

**Title each Epic `Epic N — <short title>`**, where `N` is its 1-based position in the approved Epic list (the same order you presented for review and wired dependencies against). The ordinal-bearing title is the Epic's human label everywhere downstream — commit subjects, status output, next-steps menus — so a reader sees `Epic 2 — <title>` rather than a bare ticket ID.

Write each Epic body under `/tmp/.quorum/` (`%TEMP%\.quorum` on Windows), creating the directory if absent, with a collision-resistant name, and pass it with `--body-file`: a newline before `#` in an inline body trips Claude Code's command-injection guard.

#### Setup dependencies
Set each Epic's `up_dependencies` to the sibling Epics that must land first.

#### Set Status
Create the Plan Bee and Epics `drafted`; set the Plan Bee `ready` once its Epics exist.

### 5. Report

Output markdown summary:
- Plan Bee and Epics created
- Each Epic: ID, title, status, dependencies (if any)
- Dependency relationships created

### 6. Offer Next Steps

Above the choices, say that the next skill re-reads everything from bees and disk, so a fresh session gives it the full context budget; same-session work fits only a Bee with one or two Epics. Then ask with `AskUserQuestion`:

- **Break down in fresh session** (Recommended) — run `/quo-breakdown-epic <bee-id>` in a new session.
- **Break down in this session** — load `quo-breakdown-epic` now.
- **Review first** — the user reviews the plan before going on.
- **Done for now** — the plan is saved.
