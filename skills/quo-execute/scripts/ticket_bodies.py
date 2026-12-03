#!/usr/bin/env python3
"""Write the ticket text a dispatched role works from into one scratch file.

`/quo-execute` hands each implementer the Task body, its own role's Subtask
bodies and the Epic's `## Epic-wide contracts` section; `/quo-fix-issue` hands
every role the Issue body and the approved Analyst proposal. Pasting that text
into every dispatch prompt costs the orchestrator its own context twice per
dispatch (once to read it, once to emit it), and on large units that repeat is
what drives the orchestrator to hand off. This helper copies the text straight
into a file, so the orchestrator passes only the path and the role reads the
file in full. The text is copied byte for byte, so nothing is paraphrased.

Within this helper, `fetch` is the only code that queries the ticket store, so
another ticket system needs only a new `fetch` here.

Usage
-----
    ticket_bodies.py --task <task-id> --role <engineer|test-writer|doc-writer>
    ticket_bodies.py --issue <issue-id> [--proposal <proposal-file>]

Writes `<tempdir>/.quorum/bodies-<task-id>-<role>-<suffix>.md` or
`bodies-<issue-id>-<suffix>.md` (`<tempdir>` is Python's
`tempfile.gettempdir()`: `/tmp` on most POSIX systems, `%TEMP%` on Windows),
creating `.quorum` when absent, and prints the file's path.

A `--task` file holds, in order:

- the Task's title and body;
- the body of each of the Task's Subtasks tagged with the role, in dependency
  order (a Subtask after those it depends on), ties kept in the Task's order;
- the parent Epic's `## Epic-wide contracts` section, from its heading to the
  next heading of level 1 or 2, or a line saying the Epic has none.

An `--issue` file holds the Issue's title and body, then, with `--proposal`,
the proposal's sections under the headings the role files key on, each
section's text copied whole:

- `## Authoritative design directive (from the Analyst gate)`: its
  `### Recommended approach` and `### Policy decisions this change implies`;
- `## Design context (...)`: its `### Why`, `### Alternatives considered` and
  `### Options the body did not consider`, those it has;
- `## Blast radius`: its `### Blast radius`;
- `## Design decisions for writers`: its `### Decisions for writers`.

A section runs from its exact heading to the next heading of the Analyst's
output contract, or to the `Analyst verdict:` trailer line; any other `###`
heading stays in the section it sits in. Text in no relayed section is still
copied whole, so none is dropped: the proposal's opening before its first
contract section goes right after the Issue body, and the rest (the verdict
line, and the tail that the first level-1 or level-2 heading after the
sections starts, such as an appended amendment) goes at the end. Contract
sections that are not relayed (Problem, Root cause, Upstream-fetch status,
Deferred refinements) are left out. The four directive and relay sections are
required, and a contract heading repeated before the tail fails. Fenced blocks (``` or ~~~) hold no headings. The helper
reads the proposal file as it stands and cannot tell a delta revision from a
whole one.

Each run writes a new file from the sources as they stand, so a file written
after an Approve carries the revision. The file is never deleted.

Failure (exit 2): one line on stderr. A failed read writes no file.
"""

import argparse
import json
import re
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

ROLES = ("engineer", "test-writer", "doc-writer")
CONTRACTS_HEADING = "## Epic-wide contracts"

# The Analyst's output contract (agents/analyst.md), in order.
CONTRACT_HEADINGS = (
    "### Problem", "### Root cause", "### Recommended approach", "### Decisions for writers",
    "### Blast radius", "### Policy decisions this change implies", "### Why",
    "### Alternatives considered", "### Options the body did not consider",
    "### Upstream-fetch status", "### Deferred refinements",
)

# (relay heading, proposal sections in order, required)
PROPOSAL_BLOCKS = (
    ("## Authoritative design directive (from the Analyst gate)",
     ("### Recommended approach", "### Policy decisions this change implies"), True),
    ("## Design context (Analyst's Why / Alternatives considered / Options the body did not consider)",
     ("### Why", "### Alternatives considered", "### Options the body did not consider"), False),
    ("## Blast radius", ("### Blast radius",), True),
    ("## Design decisions for writers", ("### Decisions for writers",), True),
)


class FetchError(Exception):
    pass


def fetch(ids):
    """Return {id: ticket} for the given ticket ids from `bees show-ticket`."""
    try:
        result = subprocess.run(
            ["bees", "show-ticket", "--ids", *ids],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except (FileNotFoundError, OSError) as exc:
        raise FetchError(f"could not run `bees show-ticket`: {exc}")
    if result.returncode != 0:
        detail = " ".join((result.stderr or result.stdout).split())
        raise FetchError(f"`bees show-ticket` failed: {detail}")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        raise FetchError("`bees show-ticket` returned output that is not JSON")
    tickets = data.get("tickets") if isinstance(data, dict) else None
    if not isinstance(tickets, list):
        raise FetchError("`bees show-ticket` returned no ticket list")
    found = {t.get("ticket_id"): t for t in tickets if isinstance(t, dict)}
    missing = [i for i in ids if i not in found]
    if missing:
        raise FetchError("ticket(s) not found: " + ", ".join(missing))
    return found


def dependency_order(subtasks):
    """Order Subtasks so each follows those it depends on; ties keep input order."""
    ids = [s["ticket_id"] for s in subtasks]
    by_id = dict(zip(ids, subtasks))
    placed, ordered = set(), []
    while len(ordered) < len(ids):
        progressed = False
        for i in ids:
            if i in placed:
                continue
            deps = [d for d in by_id[i].get("up_dependencies") or [] if d in by_id]
            if all(d in placed for d in deps):
                placed.add(i)
                ordered.append(by_id[i])
                progressed = True
        if not progressed:  # a cycle: keep the rest in input order
            ordered += [by_id[i] for i in ids if i not in placed]
            break
    return ordered


def fence_after(line, fence):
    """The open fence marker after `line`: a ``` or ~~~ line opens one, and only the same marker closes it."""
    stripped = line.lstrip()
    if fence is None:
        for marker in ("```", "~~~"):
            if stripped.startswith(marker):
                return marker
        return None
    return None if stripped.startswith(fence) else fence


def contracts_section(body):
    """The `## Epic-wide contracts` section of an Epic body, or None."""
    lines = body.splitlines(keepends=True)
    fence, start = None, None
    for n, line in enumerate(lines):
        was_open, fence = fence, fence_after(line, fence)
        if was_open or fence:
            continue
        if start is None:
            if line.rstrip() == CONTRACTS_HEADING:
                start = n
        elif re.match(r"^#{1,2} ", line):
            return "".join(lines[start:n])
    return "".join(lines[start:]) if start is not None else None


def compose(task, subtasks, epic):
    parts = [f"# Task {task['ticket_id']}: {task.get('title', '')}\n\n", task.get("body") or "", "\n"]
    for sub in subtasks:
        parts += [f"\n# Subtask {sub['ticket_id']}: {sub.get('title', '')}\n\n", sub.get("body") or "", "\n"]
    if epic is None:
        parts.append("\n# Epic: none (the Task has no parent)\n")
    else:
        section = contracts_section(epic.get("body") or "")
        parts.append(f"\n# Epic {epic['ticket_id']}: {epic.get('title', '')}\n\n")
        parts.append(section if section is not None else f"The Epic has no `{CONTRACTS_HEADING}` section.\n")
    return "".join(parts)


def proposal_sections(text):
    """({contract heading: section text from heading line on}, head, rest) of a proposal.

    A section runs to the next contract heading or the `Analyst verdict:` line;
    any other `###` heading stays inside it. Text in no section is kept: the
    head is what precedes the first section, the rest is everything else, in
    order. The first level-1 or level-2 heading after the sections starts a
    tail that is all rest. A contract heading repeated before the tail fails.
    """
    sections, current, fence, in_tail = {}, None, None, False
    head, rest = [], []
    for line in text.splitlines(keepends=True):
        was_open, fence = fence, fence_after(line, fence)
        if not (in_tail or was_open or fence):
            heading = line.rstrip()
            if heading in CONTRACT_HEADINGS:
                if heading in sections:
                    raise FetchError(f"the proposal repeats its `{heading}` heading")
                current = heading
                sections[current] = ""
            elif line.startswith("Analyst verdict:"):
                current = None
            elif sections and re.match(r"^#{1,2} ", line):
                current, in_tail = None, True
        if current is not None:
            sections[current] += line
        else:
            (rest if sections else head).append(line)
    return sections, "".join(head), "".join(rest)


def compose_issue(issue, proposal_text):
    parts = [f"# Issue {issue['ticket_id']}: {issue.get('title', '')}\n\n", issue.get("body") or "", "\n"]
    if proposal_text is None:
        return "".join(parts)
    sections, head, rest = proposal_sections(proposal_text)
    if head.strip():
        parts += ["\n", head]
        if not head.endswith("\n"):
            parts.append("\n")
    for relay, names, required in PROPOSAL_BLOCKS:
        found = [sections[n] for n in names if n in sections]
        if required and len(found) < len(names):
            missing = [n for n in names if n not in sections]
            raise FetchError("the proposal has no " + ", ".join(f"`{n}`" for n in missing) + " section")
        if not found:
            continue
        if len(names) == 1:  # the relay heading replaces the section's own
            found = [found[0].split("\n", 1)[1].lstrip("\n") if "\n" in found[0] else ""]
        parts += [f"\n{relay}\n\n", *found]
        if not parts[-1].endswith("\n"):
            parts.append("\n")
    if rest.strip():
        parts += ["\n", rest]
    return "".join(parts)


def write(stem, text):
    directory = Path(tempfile.gettempdir()) / ".quorum"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"bodies-{stem}-{secrets.token_hex(3)}.md"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write a Task's body, one role's Subtask bodies and the Epic's "
        "`## Epic-wide contracts`, or an Issue's body and its approved proposal's "
        "relay blocks, into a scratch file; print its path."
    )
    unit = parser.add_mutually_exclusive_group(required=True)
    unit.add_argument("--task", help="the Task's ticket id (with --role)")
    unit.add_argument("--issue", help="the Issue's ticket id")
    parser.add_argument("--role", choices=ROLES, help="the implementer role (with --task)")
    parser.add_argument("--proposal", help="the approved proposal file (with --issue)")
    try:
        args = parser.parse_args(argv)
        if args.task and (not args.role or args.proposal):
            parser.error("--task takes --role and no --proposal")
        if args.issue and args.role:
            parser.error("--issue takes no --role")
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2

    if args.issue:
        try:
            issue = fetch([args.issue])[args.issue]
            proposal = None
            if args.proposal:
                try:
                    proposal = Path(args.proposal).read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError) as exc:
                    raise FetchError(f"could not read the proposal file: {exc}")
            text = compose_issue(issue, proposal)
        except FetchError as exc:
            print(" ".join(str(exc).split()), file=sys.stderr)
            return 2
        try:
            path = write(args.issue, text)
        except OSError as exc:
            print(" ".join(f"could not write the bodies file: {exc}".split()), file=sys.stderr)
            return 2
        print(path)
        return 0

    try:
        task = fetch([args.task])[args.task]
        children = task.get("children") or []
        tagged = []
        if children:
            found = fetch(children)
            tagged = [found[c] for c in children if args.role in (found[c].get("tags") or [])]
        parent = task.get("parent")
        epic = fetch([parent])[parent] if parent else None
    except FetchError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    try:
        path = write(f"{args.task}-{args.role}", compose(task, dependency_order(tagged), epic))
    except OSError as exc:
        print(" ".join(f"could not write the bodies file: {exc}".split()), file=sys.stderr)
        return 2
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
