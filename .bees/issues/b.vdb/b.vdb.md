---
id: b.vdb
type: bee
title: Analyst recommends measuring first, as its own Issue, when a design's constants depend on measurements of the code as it stands
status: open
created_at: '2026-12-08T10:34:10.931927'
schema_version: '0.1'
reference_materials: null
guid: vdbwxpbujyzsfrjobco5njkup4id9ywb
---

## Description

In `/quo-fix-issue`, the Analyst approved designs whose constants depended on measurements not yet taken, and staged the measuring inside one build run. Each new measurement re-opened the design.

### Evidence

- **live_edit b.yd5** ("refit the send-priced admission charges", reported by live_edit's planner on 2026-12-08):
  - the Analyst's design was measure → fit → wire, with measuring stages S0–S7 inside one build run;
  - about 14 h of wall clock (about 7 h of agent time), through three Analyst revisions;
  - a shape the first measurements never covered overran its charge;
  - the planner closed it at its reviewed scope and split the rest into a measure-and-decide Issue and a build Issue.
  - Files are in `~/.quorum-scratch` (b.yd5's manifest, gates and proposals).
- **b.z8m** (b.t9j's item 2) was declined because its measurement was of the change itself, so measuring couldn't come first. b.yd5's could: it measured the code as it stands.
- **The breakdown already measures first** (b.txn). Fix-issue has no breakdown, so the only place to see it is the Analyst's proposal and gate.
- **Three questions:**
  - how often: twice in fix-issue (b.z8m, b.yd5), and only b.yd5 was separable;
  - announces itself: no, only late, when a measurement reopens the design;
  - recovered unaided: no; the planner split it, and now checks for it in its own rules.

### Goal

One sentence in `agents/analyst.md`'s existing scope-split recommendation. When the design's constants depend on measurements of the code as it stands, recommend measuring first as its own Issue, with the build as a second Issue, so the split is visible at the Analyst gate.

- It goes through the existing carrier: the `### Blast radius` scope-split line and its mirrored `### Deferred refinements` bullet, which the gate preamble already surfaces.
- No new section or field. live_edit asked for a required `### Measurement dependence` line in every proposal; that was declined as a new contract that most proposals would fill with "none".

### Constraints

- About +30 shipped words. Restructure, don't append.
- A measurement of the change itself (b.z8m's shape) stays inside the build, because it can't come first.
- Check the readers: the gate preamble's scope-split mention in both bodies, breakdown's measure-first clause (it should agree), `docs/sdd.md`, tests.
- One cold review under the exit rule.

