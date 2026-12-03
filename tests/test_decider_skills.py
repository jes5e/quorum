"""Contracts of the four decider-session skills (`quo-decider-*`).

A decider session hands its job to a successor across sessions, so the strings
one decider writes and the next one waits for are a contract between two
agents, and the skill names are read outside quorum: a supervisor's launcher
sends `/quo-decider-takeover` and `/quo-decider-resume` by name, and project
playbooks name the skills. This module pins those strings in every file that
emits or reads them, never a prose sentence:

  (a) each skill's frontmatter `name` matches its directory, and every
      `/quo-decider-*` mention resolves to a skill that exists;
  (b) `Takeover done` (takeover emits, handoff waits for it) and
      `Handover complete` (handoff emits, takeover ends on it), never with a
      trailing period, which an earlier fork used and the operator retired;
  (c) the handover check question, verbatim (operator policy);
  (d) the two file names every decider writes and its successor reads;
  (e) `--decider` on the restart command, which `/quo-execute` and
      `/quo-fix-issue` parse;
  (f) every bundled path a skill names, resolved from its base directory.
"""

import re

import pytest

from conftest import DECIDER_SKILLS, REF_AGENT_DIRECTOR, REPO_ROOT, read

HANDOFF = read(DECIDER_SKILLS["quo-decider-handoff"])
TAKEOVER = read(DECIDER_SKILLS["quo-decider-takeover"])
TEXTS = {name: read(path) for name, path in DECIDER_SKILLS.items()}

CHECK_QUESTION = (
    "Now that you've taken over, have you read everything you need to in order to be the new decider? "
    "Do you know when to do things in the foreground and when to use subagents or worker sessions? "
    "Do you know what criteria to apply when answering a question from another session?"
)


@pytest.mark.parametrize("name", sorted(DECIDER_SKILLS))
def test_frontmatter_name_matches_the_directory(name):
    assert re.search(rf"^name: {re.escape(name)}$", TEXTS[name], flags=re.M), name


@pytest.mark.parametrize("name", sorted(DECIDER_SKILLS))
def test_every_decider_skill_mention_resolves_and_no_retired_name_remains(name):
    text = TEXTS[name]
    for mentioned in re.findall(r"/(quo-decider-[a-z]+)", text):
        assert mentioned in DECIDER_SKILLS, f"{name} names a skill that does not exist: /{mentioned}"
    assert "orchestrator-" not in text, f"{name} still names a retired orchestrator-* skill"


@pytest.mark.parametrize("message", ["Takeover done", "Handover complete"])
def test_handover_messages_are_in_their_emitter_and_reader_without_a_period(message):
    for text in (HANDOFF, TAKEOVER):
        assert message in text
    for name, text in TEXTS.items():
        assert f"{message}." not in text, f"{name} carries the retired period form of {message!r}"


def test_handover_check_question_is_verbatim():
    assert CHECK_QUESTION in HANDOFF


@pytest.mark.parametrize("name", sorted(DECIDER_SKILLS))
def test_both_decider_file_names_are_in_every_skill(name):
    for filename in ("decider_playbook.md", "decider_state.md"):
        assert filename in TEXTS[name], f"{name} lacks {filename}"


@pytest.mark.parametrize("name", ["quo-decider-takeover", "quo-decider-resume"])
def test_restart_command_carries_decider(name):
    assert "`--decider`" in TEXTS[name]


BASE = "<this skill's base directory>/"


@pytest.mark.parametrize("name", sorted(DECIDER_SKILLS))
def test_bundled_paths_resolve_from_the_skill_base_directory(name):
    skill_dir = REPO_ROOT / "skills" / name
    paths = re.findall(r"`" + re.escape(BASE) + r"([^`]*)`", TEXTS[name])
    for rel in paths:
        # A placeholder (`<supervisor>.md`) names a file in its directory: check the directory.
        rel = rel.split("<", 1)[0]
        target = (skill_dir / rel).resolve()
        assert target.exists(), f"{name}: {BASE}{rel} does not resolve"


def test_the_agent_director_reference_ships_where_the_skills_look():
    assert (REPO_ROOT / REF_AGENT_DIRECTOR).is_file()
