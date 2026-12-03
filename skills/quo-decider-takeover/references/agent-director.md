# agent-director

For a decider whose playbook names agent-director as its session supervisor. Its flags are in its `docs/cli-reference.md` (`_` written as `-`); per-verb `--help` lists none yet. Delete a fact here once agent-director's help carries it.

- **First prompt:** `spawn` takes it as its last argument, after `--`; agent flags (`--name`, `--model`) go after `--` too, before it.
- **Names:** `-- --name <name>` gives a Claude session a fixed messaging name that survives `resume`. Without it, the `ListAgents` name comes from the folder: sessions in one folder share it, and it changes on every replace and resume.
- **Replacing a worker:** `spawn --instance-id <id> --reuse-finished … -- "<resume command>"`, once the row reads `ended` or `missing`.
- **Pausing:** `pause` works only on a row reading `waiting`. It leaves the row `ended`, the conversation kept for `resume`.
- **Ending your own session:** `TaskStop` every background task you started, since one left running stops a pause's exit at a confirmation nobody answers if your kill is blocked and someone pauses you instead. Then run `agent-director kill --instance-id <id>` as a plain command, with the id from `AGENT_DIRECTOR_INSTANCE_ID`; `pause` refuses you mid-turn. Exit code 137 is you ending.
