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
`bodies-<issue-id>-<suffix>.md` (`<tempdir>` is `/tmp` on POSIX and `%TEMP%`
on Windows, literally; see `scratch_root`), creating `.quorum` private to the
user when absent, and prints the file's path.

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
- `## Blast radius`: its `### Blast radius`;
- `## Design decisions for writers`: its `### Decisions for writers`.

then, under `## The rest of the proposal, verbatim`, every other line of the
proposal in its order, so no line is dropped by construction.

A section runs from its exact heading to the next heading of the Analyst's
output contract, or to the `Analyst verdict:` trailer line; any other `###`
heading stays in the section it sits in. The first level-1 or level-2 heading
after the first contract heading starts a tail that is all rest, such as an appended
amendment. Every contract heading but `### Upstream-fetch status` is required, and
a contract heading repeated before the tail fails. Fenced blocks (``` or ~~~) hold no headings.

Each run writes a new file from the sources as they stand, so a file written
after an Approve carries the revision. The file is never deleted.

Failure (exit 2): one line on stderr. A failed read writes no file. A write the
folder's permissions refuse (a sandbox that doesn't allow it, say) names the
folder and how to allow it, since quorum writes its scratch files nowhere else.
"""

import argparse
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

ROLES = ("engineer", "test-writer", "doc-writer")
CONTRACTS_HEADING = "## Epic-wide contracts"

REST_HEADING = "## The rest of the proposal, verbatim"

# The Analyst's output contract (agents/analyst.md), in order.
CONTRACT_HEADINGS = (
    "### Problem", "### Root cause", "### Recommended approach", "### Decisions for writers",
    "### Blast radius", "### Policy decisions this change implies", "### Why",
    "### Alternatives considered", "### Options the body did not consider",
    "### Upstream-fetch status", "### Deferred refinements",
)

# The contract asks for `### Upstream-fetch status` only when the Issue has
# reference_materials; every other heading is in every whole proposal.
REQUIRED_HEADINGS = tuple(h for h in CONTRACT_HEADINGS if h != "### Upstream-fetch status")

# (relay heading, proposal sections in order)
PROPOSAL_BLOCKS = (
    ("## Authoritative design directive (from the Analyst gate)",
     ("### Recommended approach", "### Policy decisions this change implies")),
    ("## Blast radius", ("### Blast radius",)),
    ("## Design decisions for writers", ("### Decisions for writers",)),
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
    """({relayed heading: section text from heading line on}, rest, contract headings seen) of a proposal.

    A section runs to the next contract heading or the `Analyst verdict:` line;
    any other `###` heading stays inside it. Every line in no relayed section
    is rest, in order, so no line is lost. The first level-1 or level-2 heading
    after a contract heading starts a tail that is all rest. A contract heading
    repeated before the tail fails.
    """
    relayed = {n for _, names in PROPOSAL_BLOCKS for n in names}
    sections, seen, current, fence, in_tail = {}, set(), None, None, False
    rest = []
    for line in text.splitlines(keepends=True):
        was_open, fence = fence, fence_after(line, fence)
        if not (in_tail or was_open or fence):
            heading = line.rstrip()
            if heading in CONTRACT_HEADINGS:
                if heading in seen:
                    raise FetchError(f"the proposal repeats its `{heading}` heading")
                seen.add(heading)
                current = heading if heading in relayed else None
                if current:
                    sections[current] = ""
            elif line.startswith("Analyst verdict:"):
                current = None
            elif seen and re.match(r"^#{1,2} ", line):
                current, in_tail = None, True
        if current is not None:
            sections[current] += line
        else:
            rest.append(line)
    return sections, "".join(rest), seen


def compose_issue(issue, proposal_text):
    parts = [f"# Issue {issue['ticket_id']}: {issue.get('title', '')}\n\n", issue.get("body") or "", "\n"]
    if proposal_text is None:
        return "".join(parts)
    sections, rest, seen = proposal_sections(proposal_text)
    missing = [h for h in REQUIRED_HEADINGS if h not in seen]
    if missing:
        raise FetchError("the proposal has no " + ", ".join(f"`{h}`" for h in missing) + " heading line")
    for relay, names in PROPOSAL_BLOCKS:
        found = [sections[n] for n in names]
        if len(names) == 1:  # the relay heading replaces the section's own
            found = [found[0].split("\n", 1)[1].lstrip("\n") if "\n" in found[0] else ""]
        parts += [f"\n{relay}\n\n", *found]
        if not parts[-1].endswith("\n"):
            parts.append("\n")
    if rest.strip():
        parts += [f"\n{REST_HEADING}\n\n", rest]
    return "".join(parts)


def scratch_root():
    """`/tmp` on POSIX, `%TEMP%` on Windows: the literal folder every skill names.

    Never `tempfile.gettempdir()` on POSIX, which differs between processes on
    macOS and under a sandbox (on Windows, only if `TEMP` is unset).
    """
    if os.name == "nt":
        return Path(os.environ.get("TEMP") or tempfile.gettempdir())
    return Path("/tmp")


def write(stem, text):
    directory = scratch_root() / ".quorum"
    # Private to the user: the folder holds ticket text and run state.
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name != "nt":
        try:
            st = directory.stat()
            if st.st_uid == os.getuid() and st.st_mode & 0o077:
                directory.chmod(st.st_mode & 0o700)
        except OSError:
            pass
    path = directory / f"bodies-{stem}-{secrets.token_hex(3)}.md"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    return path


def write_failure(exc):
    """The one stderr line for a failed write."""
    if isinstance(exc, PermissionError):
        directory = scratch_root() / ".quorum"
        return (f"cannot write {directory}: {exc.strerror}. Quorum writes its scratch files only there; "
                "allow writes to it (a sandbox may be refusing them), or run /quo-setup, which checks it and offers to")
    return " ".join(f"could not write the bodies file: {exc}".split())


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write a Task's body, one role's Subtask bodies and the Epic's "
        "`## Epic-wide contracts`, or an Issue's body and a proposal's "
        "relay blocks, into a scratch file; print its path."
    )
    unit = parser.add_mutually_exclusive_group(required=True)
    unit.add_argument("--task", help="the Task's ticket id (with --role)")
    unit.add_argument("--issue", help="the Issue's ticket id")
    parser.add_argument("--role", choices=ROLES, help="the implementer role (with --task)")
    parser.add_argument("--proposal", help="the proposal file (with --issue)")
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
            print(write_failure(exc), file=sys.stderr)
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
        print(write_failure(exc), file=sys.stderr)
        return 2
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
