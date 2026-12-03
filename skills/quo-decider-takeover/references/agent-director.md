# agent-director

For a decider whose playbook names agent-director as its supervisor. Its flags are in `docs/cli-reference.md` of https://github.com/gabemahoney/agent-director (the doc spells flags with `_`; the command line takes `-`); per-verb `--help` lists none yet. Delete a fact here once agent-director's help carries it.

- **First prompt and names:** `spawn` takes the first prompt as its last argument, after `--`; agent flags go after `--` too, before it. `-- --name <name>` gives a Claude session a fixed messaging name that survives `resume`. Without it, the `ListAgents` name comes from the folder: sessions in one folder share it, and it changes on every replace and resume.
- **Replacing a worker:** `spawn --instance-id <id> --reuse-finished … -- "<resume command>"`, once the row reads `ended` or `missing`.
- **Pausing:** `pause` works only on a row reading `waiting`. It leaves the row `ended`, the conversation kept for `resume`.
- **Ending your own session:** first `TaskStop` every background task you started: if your kill is blocked and someone pauses you instead, a task still running holds the exit at a confirmation nobody answers. Then run `agent-director kill --instance-id <id>` as a plain command, the id from `AGENT_DIRECTOR_INSTANCE_ID`; `pause` refuses you mid-turn. Exit code 137 is you ending.
