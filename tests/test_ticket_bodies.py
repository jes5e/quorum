"""Unit + CLI-contract tests for ticket_bodies.py.

The ticket store is faked in-process by monkeypatching `subprocess.run`, and
in the CLI test by a fake `bees` executable on PATH that serves canned
`show-ticket` JSON. Output goes to a temp directory, never the real one.
"""

import json
import os
import stat
import subprocess
import sys

import pytest

from conftest import AGENT_ANALYST, TICKET_BODIES, load_script, read, script_path

mod = load_script(TICKET_BODIES)
SCRIPT = script_path(TICKET_BODIES)
SHIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "helper_shim.py")

EPIC_BODY = (
    "## Description\n\nEpic prose.\n\n"
    "## Epic-wide contracts\n\n### S1 — re-grep\n\n- `snake_case_ident` stays.\n"
    "```text\n## not a heading inside a fence\n```\n\n"
    "## Scope\n\nnot relayed\n"
)

TICKETS = {
    "t2.a": {"ticket_id": "t2.a", "title": "Task A", "body": "Task body — `Ident_1`.\n",
             "parent": "t1.e", "children": ["t3.d", "t3.w", "t3.e"], "tags": []},
    "t3.d": {"ticket_id": "t3.d", "title": "second engineer", "body": "D body\n",
             "tags": ["engineer"], "up_dependencies": ["t3.e"]},
    "t3.w": {"ticket_id": "t3.w", "title": "docs", "body": "W body\n",
             "tags": ["doc-writer"], "up_dependencies": []},
    "t3.e": {"ticket_id": "t3.e", "title": "first engineer", "body": "E body\n",
             "tags": ["engineer"], "up_dependencies": []},
    "t1.e": {"ticket_id": "t1.e", "title": "Epic", "body": EPIC_BODY, "children": ["t2.a"]},
}


class _Done:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


def _serve(tickets):
    def run(cmd, **kw):
        assert cmd[:3] == ["bees", "show-ticket", "--ids"]
        ids = cmd[3:]
        found = [tickets[i] for i in ids if i in tickets]
        missing = [i for i in ids if i not in tickets]
        return _Done(stdout=json.dumps({"status": "success", "tickets": found, "not_found": missing}))
    return run


@pytest.fixture
def store(monkeypatch, tmp_path):
    monkeypatch.setattr(mod.subprocess, "run", _serve(TICKETS))
    monkeypatch.setattr(mod, "scratch_root", lambda: tmp_path)
    return tmp_path


def _run(capsys, *argv):
    code = mod.main(list(argv))
    out = capsys.readouterr()
    return code, out.out.strip(), out.err.strip()


def test_engineer_file_holds_task_own_subtasks_in_dependency_order_and_contracts(store, capsys):
    code, out, _ = _run(capsys, "--task", "t2.a", "--role", "engineer")
    assert code == 0
    path = store / ".quorum" / os.path.basename(out)
    assert out == str(path) and path.name.startswith("bodies-t2.a-engineer-")
    text = path.read_text(encoding="utf-8")
    assert text.index("Task body — `Ident_1`.") < text.index("E body") < text.index("D body")
    assert "W body" not in text
    assert "### S1 — re-grep" in text and "`snake_case_ident` stays." in text
    assert "## not a heading inside a fence" in text
    assert "not relayed" not in text and "Epic prose." not in text


def test_bodies_are_copied_byte_for_byte(store, capsys):
    _, out, _ = _run(capsys, "--task", "t2.a", "--role", "engineer")
    text = open(out, encoding="utf-8", newline="").read()
    for tid in ("t2.a", "t3.e", "t3.d"):
        assert TICKETS[tid]["body"] in text


def test_each_run_writes_a_new_file(store, capsys):
    _, first, _ = _run(capsys, "--task", "t2.a", "--role", "doc-writer")
    _, second, _ = _run(capsys, "--task", "t2.a", "--role", "doc-writer")
    assert first != second
    assert os.path.exists(first) and os.path.exists(second)


def test_epic_without_contracts_section_says_so(monkeypatch, store, capsys):
    tickets = dict(TICKETS, **{"t1.e": dict(TICKETS["t1.e"], body="## Description\n\nno contracts\n")})
    monkeypatch.setattr(mod.subprocess, "run", _serve(tickets))
    _, out, _ = _run(capsys, "--task", "t2.a", "--role", "engineer")
    assert "The Epic has no `## Epic-wide contracts` section." in open(out, encoding="utf-8").read()


def test_contracts_heading_must_match_exactly():
    assert mod.contracts_section("## Epic-wide contracts (old)\n\nx\n") is None
    assert mod.contracts_section("## Epic-wide contracts\nx\n# Top\ny\n") == "## Epic-wide contracts\nx\n"
    assert mod.contracts_section("## Epic-wide contracts\nx\n### keep\ny\n") == "## Epic-wide contracts\nx\n### keep\ny\n"


def test_dependency_cycle_keeps_input_order():
    a = {"ticket_id": "a", "up_dependencies": ["b"]}
    b = {"ticket_id": "b", "up_dependencies": ["a"]}
    assert [s["ticket_id"] for s in mod.dependency_order([a, b])] == ["a", "b"]


def test_missing_ticket_fails_with_one_line_and_no_file(store, capsys):
    code, out, err = _run(capsys, "--task", "t2.nope", "--role", "engineer")
    assert code == 2 and out == "" and "t2.nope" in err and "\n" not in err
    assert not (store / ".quorum").exists()


def test_store_failure_fails_with_one_line(monkeypatch, store, capsys):
    monkeypatch.setattr(mod.subprocess, "run", lambda *a, **k: _Done(returncode=1, stderr="boom\nsecond line\n"))
    code, _, err = _run(capsys, "--task", "t2.a", "--role", "engineer")
    assert code == 2 and "boom second line" in err and "\n" not in err


def test_unwritable_scratch_dir_fails_with_one_line(monkeypatch, store, capsys):
    blocker = store / "not-a-dir"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setattr(mod, "scratch_root", lambda: blocker)
    code, out, err = _run(capsys, "--task", "t2.a", "--role", "engineer")
    assert code == 2 and out == "" and err.startswith("could not write the bodies file") and "\n" not in err


@pytest.mark.parametrize("argv", [("--task", "t2.a", "--role", "engineer"), ("--issue", "t2.a")])
def test_a_refused_write_names_the_folder_and_how_to_allow_it(monkeypatch, store, capsys, argv):
    def refuse(*a, **k):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(mod, "open", refuse, raising=False)
    code, out, err = _run(capsys, *argv)
    assert code == 2 and out == "" and "\n" not in err
    assert err.startswith(f"cannot write {store / '.quorum'}: Operation not permitted.")
    assert "only there" in err and "/quo-setup" in err


def test_the_scratch_root_is_literal_on_posix(monkeypatch):
    if os.name == "nt":
        monkeypatch.setenv("TEMP", "C:\\quorum-test-temp")
        assert mod.scratch_root() == mod.Path("C:\\quorum-test-temp")
    else:
        monkeypatch.setenv("TMPDIR", "/somewhere/else")
        monkeypatch.setattr(mod.tempfile, "tempdir", None)
        assert mod.scratch_root() == mod.Path("/tmp")


@pytest.mark.skipif(os.name == "nt", reason="POSIX modes")
def test_the_folder_is_created_private_and_an_open_one_is_tightened(store, capsys):
    _run(capsys, "--task", "t2.a", "--role", "engineer")
    assert stat.S_IMODE((store / ".quorum").stat().st_mode) == 0o700
    (store / ".quorum").chmod(0o755)
    _run(capsys, "--task", "t2.a", "--role", "engineer")
    assert stat.S_IMODE((store / ".quorum").stat().st_mode) == 0o700


def test_unknown_role_is_refused(store, capsys):
    code, _, _ = _run(capsys, "--task", "t2.a", "--role", "pm")
    assert code == 2


def test_task_mode_requires_role_and_takes_no_proposal(store, capsys):
    assert _run(capsys, "--task", "t2.a")[0] == 2
    assert _run(capsys, "--task", "t2.a", "--role", "engineer", "--proposal", "p.md")[0] == 2
    assert _run(capsys, "--issue", "b.i", "--role", "engineer")[0] == 2


# --- --issue mode ----------------------------------------------------------------

ISSUE = {"ticket_id": "b.i", "title": "An Issue", "body": "## Description\n\nIssue body — `Ident_2`.\n"}

PROPOSAL = (
    "## Design Proposal for b.i\n\n"
    "### Problem\n\nnot relayed\n\n"
    "### Root cause\n\nThe cause.\n\n"
    "### Recommended approach\n\nDo R-A — `keep_this_ident`.\n"
    "```text\n### not a heading inside a fence\n```\n\n"
    "### Decisions for writers\n\nNone — the approach leaves no test or doc decision to the writers.\n\n"
    "### Blast radius\n\n- I1: sites `a.rs:1` (pattern `foo`)\n\n"
    "### Policy decisions this change implies\n\nNone — the recommendation leaves no policy question open.\n\n"
    "### Why\n\nBecause.\n\n"
    "### Alternatives considered\n\n- alt\n\n"
    "### Options the body did not consider\n\n- opt\n\n"
    "Analyst verdict: recommend-as-stated\n\n"
    "### Deferred refinements\nNone\n"
)


@pytest.fixture
def issue_store(monkeypatch, tmp_path):
    monkeypatch.setattr(mod.subprocess, "run", _serve({"b.i": ISSUE}))
    monkeypatch.setattr(mod, "scratch_root", lambda: tmp_path)
    proposal = tmp_path / "proposal-b.i-x.md"
    proposal.write_text(PROPOSAL, encoding="utf-8")
    return tmp_path, proposal


def test_issue_file_without_proposal_holds_the_body_only(issue_store, capsys):
    tmp, _ = issue_store
    code, out, _ = _run(capsys, "--issue", "b.i")
    assert code == 0 and os.path.basename(out).startswith("bodies-b.i-")
    text = open(out, encoding="utf-8", newline="").read()
    assert ISSUE["body"] in text and "## Blast radius" not in text


def test_issue_file_carries_the_proposal_under_the_relay_headings(issue_store, capsys):
    _, proposal = issue_store
    _, out, _ = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    text = open(out, encoding="utf-8", newline="").read()
    order = [ISSUE["body"], "## Authoritative design directive (from the Analyst gate)",
             "## Blast radius", "## Design decisions for writers", "## The rest of the proposal, verbatim",
             "### Why"]
    assert [text.index(s) for s in order] == sorted(text.index(s) for s in order)
    assert "Do R-A — `keep_this_ident`.\n```text\n### not a heading inside a fence\n```\n" in text
    assert "### Policy decisions this change implies\n\nNone — the recommendation leaves no policy question open." in text
    assert "## Blast radius\n\n- I1: sites `a.rs:1` (pattern `foo`)\n" in text
    assert "None — the approach leaves no test or doc decision to the writers." in text
    assert "Because." in text and "- opt" in text
    assert "### Blast radius" not in text


@pytest.mark.parametrize("extra", [
    lambda p: "## APPROVED with one amendment\n\nThe amendment overrides R-A.\n\n" + p,
    lambda p: "> APPROVED, binding conditions: keep X.\n\n" + p,
    lambda p: p + "\n### Approved clarifications (decider)\n\nUse X.\n",
])
def test_every_line_outside_the_relayed_sections_follows_under_the_rest_heading(issue_store, capsys, extra):
    _, proposal = issue_store
    source = extra(PROPOSAL)
    proposal.write_text(source, encoding="utf-8")
    _, out, _ = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    text = open(out, encoding="utf-8", newline="").read()
    rest = text[text.index("## The rest of the proposal, verbatim"):]
    assert text.index("## Design decisions for writers") < text.index("## The rest of the proposal, verbatim")
    for line in ("not relayed", "Analyst verdict: recommend-as-stated", "### Deferred refinements"):
        assert line in rest
    relayed = text[:text.index("## The rest of the proposal, verbatim")]
    for line in source.splitlines():
        if line.strip() and line.rstrip() not in mod.CONTRACT_HEADINGS:
            assert line in relayed or line in rest, line


def test_missing_required_proposal_section_fails_with_one_line_and_no_file(issue_store, capsys):
    tmp, proposal = issue_store
    proposal.write_text(PROPOSAL.replace("### Blast radius", "### Blast radius (amended entries)"), encoding="utf-8")
    code, out, err = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    assert code == 2 and out == "" and "`### Blast radius`" in err and "\n" not in err
    assert not (tmp / ".quorum").exists()


@pytest.mark.parametrize("heading", mod.REQUIRED_HEADINGS)
def test_a_proposal_missing_any_required_heading_fails_naming_it(issue_store, capsys, heading):
    tmp, proposal = issue_store
    proposal.write_text(PROPOSAL.replace(heading + "\n", "### Unrelated\n"), encoding="utf-8")
    code, out, err = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    assert code == 2 and out == "" and f"`{heading}`" in err and "\n" not in err
    assert not (tmp / ".quorum").exists()


def test_a_delta_revision_fails_naming_every_missing_heading(issue_store, capsys):
    # b.54d revision 3's shape: the changed sections only, leaning on revision 2.
    _, proposal = issue_store
    delta = PROPOSAL.replace("### Problem\n\nnot relayed\n\n### Root cause\n\nThe cause.\n\n", "")
    delta = delta.replace("### Why\n\nBecause.\n\n### Alternatives considered\n\n- alt\n\n"
                          "### Options the body did not consider\n\n- opt\n\n",
                          "All other sections: unchanged from revision 2.\n\n")
    proposal.write_text(delta, encoding="utf-8")
    code, _, err = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    assert code == 2
    assert err == ("the proposal has no `### Problem`, `### Root cause`, `### Why`, `### Alternatives considered`, "
                   "`### Options the body did not consider` heading line")


def test_upstream_fetch_status_is_not_required(issue_store, capsys):
    _, proposal = issue_store
    assert "### Upstream-fetch status" not in PROPOSAL
    assert "### Upstream-fetch status" not in mod.REQUIRED_HEADINGS
    assert _run(capsys, "--issue", "b.i", "--proposal", str(proposal))[0] == 0


def test_every_contract_heading_the_helper_parses_is_one_the_analyst_emits():
    analyst = read(AGENT_ANALYST)
    assert [h for h in mod.CONTRACT_HEADINGS if h not in analyst] == []


def test_a_non_contract_subheading_stays_in_its_section(issue_store, capsys):
    _, proposal = issue_store
    proposal.write_text(PROPOSAL.replace("Do R-A", "### B.2 — second stage\n\nB.2 text.\n\nDo R-A"), encoding="utf-8")
    _, out, _ = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    text = open(out, encoding="utf-8").read()
    assert "### B.2 — second stage\n\nB.2 text." in text
    assert text.index("B.2 text.") < text.index("## Blast radius")


def test_an_appended_tail_is_carried_whole_at_the_end(issue_store, capsys):
    _, proposal = issue_store
    tail = "## AMENDMENT (premise check)\n\n### Blast radius\n\n- I1 replaced\n"
    proposal.write_text(PROPOSAL + "\n" + tail, encoding="utf-8")
    _, out, _ = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    text = open(out, encoding="utf-8", newline="").read()
    assert text.endswith(tail)
    assert text.index("## Design decisions for writers") < text.index("## AMENDMENT")


def test_a_decorated_contract_heading_is_named_as_a_missing_heading_line(issue_store, capsys):
    tmp, proposal = issue_store
    decorated = PROPOSAL.replace("### Recommended approach\n", "### Recommended approach (directive on this base)\n")
    proposal.write_text(decorated + "\n## Amendment by premise check\n\nx\n", encoding="utf-8")
    code, out, err = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    assert code == 2 and out == "" and "\n" not in err
    assert err == "the proposal has no `### Recommended approach` heading line"


def test_a_repeated_contract_heading_fails_naming_it(issue_store, capsys):
    tmp, proposal = issue_store
    proposal.write_text(PROPOSAL.replace("### Why\n", "### Blast radius\n\nagain\n\n### Why\n"), encoding="utf-8")
    code, out, err = _run(capsys, "--issue", "b.i", "--proposal", str(proposal))
    assert code == 2 and out == "" and "`### Blast radius`" in err and "\n" not in err
    assert not (tmp / ".quorum").exists()


def test_a_tilde_fence_holds_no_heading():
    fenced = "~~~sh\n# a shell comment\n## not a heading\n~~~\n"
    sections, rest, _ = mod.proposal_sections("### Recommended approach\n\n" + fenced + "\n### Why\n\nw\n")
    assert rest == "### Why\n\nw\n" and fenced in sections["### Recommended approach"]
    assert mod.contracts_section("## Epic-wide contracts\n" + fenced + "x\n") == "## Epic-wide contracts\n" + fenced + "x\n"


def test_missing_proposal_file_fails_with_one_line(issue_store, capsys):
    tmp, _ = issue_store
    code, out, err = _run(capsys, "--issue", "b.i", "--proposal", str(tmp / "gone.md"))
    assert code == 2 and out == "" and err.startswith("could not read the proposal file") and "\n" not in err


def test_missing_issue_fails_with_one_line(issue_store, capsys):
    code, out, err = _run(capsys, "--issue", "b.nope")
    assert code == 2 and out == "" and "b.nope" in err


@pytest.mark.skipif(sys.platform == "win32", reason="fake executable is a POSIX script")
def test_cli_end_to_end_with_fake_store(tmp_path):
    bindir = tmp_path / "bin"
    bindir.mkdir()
    fake = bindir / "bees"
    fake.write_text(
        "#!" + sys.executable + "\n"
        "import json, sys\n"
        f"T = json.loads({json.dumps(json.dumps(TICKETS))})\n"
        "ids = sys.argv[3:]\n"
        "print(json.dumps({'tickets': [T[i] for i in ids if i in T]}))\n",
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ["PATH"],
               QUORUM_TEST_SCRATCH_ROOT=str(tmp_path))
    result = subprocess.run([sys.executable, str(SHIM), str(SCRIPT), "--task", "t2.a", "--role", "doc-writer"],
                            capture_output=True, text=True, env=env)
    assert result.returncode == 0, result.stderr
    assert os.path.dirname(result.stdout.strip()) == str(tmp_path / ".quorum")
    text = open(result.stdout.strip(), encoding="utf-8").read()
    assert "W body" in text and "E body" not in text
