"""Contracts of `/quo-setup`'s mode for someone else's project.

In that mode setup writes quorum's two settings sections to
`<repo>-quorum/quorum.md` beside the repo's main working tree instead of its CLAUDE.md,
and every reader of those sections finds them through one sentence. The
readers share no file they could cite instead, so the sentence is pinned
byte-identical in each, as the orchestrators' manifest lead statements are.
"""

import pytest

from conftest import REPO_ROOT, read

LOCATOR = (
    "Quorum's settings (`## Documentation Locations`, `## Build Commands`): "
    "`<repo>-quorum/quorum.md` beside the main working tree if present, else CLAUDE.md."
)

# Every shipped file that reads `## Documentation Locations` or `## Build Commands`, or the guides they name.
READERS = [
    "skills/quo-execute/SKILL.md",
    "skills/quo-fix-issue/SKILL.md",
    "skills/quo-breakdown-epic/SKILL.md",
    "skills/quo-file-issue/SKILL.md",
    "skills/quo-plan/SKILL.md",
    "skills/quo-plan-from-specs/SKILL.md",
    "skills/quo-write-prd/SKILL.md",
    "skills/quo-write-sdd/SKILL.md",
    "skills/quo-engineer-review/SKILL.md",
    "skills/quo-doc-writer-review/SKILL.md",
    "skills/quo-status/SKILL.md",
    "skills/quo-spec-review/SKILL.md",
    "skills/quo-test-writer-review/SKILL.md",
    "skills/quo-execute/references/post-completion-prompt.md",
    "agents/engineer.md",
    "agents/test-writer.md",
    "agents/doc-writer.md",
    "agents/pm.md",
    "agents/analyst.md",
]


@pytest.mark.parametrize("relpath", READERS)
def test_every_settings_reader_carries_the_locator(relpath):
    assert LOCATOR in read(REPO_ROOT / relpath), (
        f"{relpath} reads quorum's settings but lacks the locator sentence, "
        "so it would miss them in a repo set up as someone else's project"
    )


SETUP = read(REPO_ROOT / "skills/quo-setup/SKILL.md")


@pytest.mark.parametrize(
    "literal",
    [
        "### Someone else's project",
        "**This project uses quorum**",
        "**Someone else's project**",
        "`<repo>-quorum/quorum.md`",
        "fall through to the slow path starting at *Someone else's project*",
    ],
)
def test_setup_carries_the_mode_contract(literal):
    assert literal in SETUP


REFERENCE = "references/someone-elses-project.md"


def test_setup_sends_the_mode_to_a_reference_that_ships():
    # Setup cites the file from its own base directory, as the decider skills do.
    assert f"`<this skill's base directory>/{REFERENCE}`" in SETUP
    assert (REPO_ROOT / "skills/quo-setup" / REFERENCE).is_file()


@pytest.mark.parametrize(
    "literal",
    ["`<repo>-quorum/`", "`quorum.md`", "git repository", "never push"],
)
def test_the_reference_carries_the_folder_and_its_commit_goal(literal):
    assert literal in read(REPO_ROOT / "skills/quo-setup" / REFERENCE)
