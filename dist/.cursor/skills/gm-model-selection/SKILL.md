---
name: gm-model-selection
description: "Choose the model of each agent from what the clients offer now, highest first, and record who checked it."
user-invocable: false
---

# Choose the model of each agent from what the clients offer now, highest first, and record who checked it.

**Owns:** model selection. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

The foundation names an order of model families, never a model id. `.engineering/models.json` has the tiers, each with its families from the highest down, and the clients that have a family. The `tier` in `.engineering/agents/<id>.json` puts a role in a tier; a specialist has the tier of the role it extends. The workspace chooses the exact model and owns the choice: `models` in `.engineering/profile.json`. A client takes one model per agent file and has no list of fallbacks there, so the fallback is chosen here, when the files are written.

Work in a GrayMoon Feature. Do this for each client in `providers`; the agent files of another client stay without a model.

## Find out

Establish what is available now. Never take it from memory, from an earlier list or from this file.

- **Cursor**: run `agent models`, or `cursor-agent models` where the command has its older name. It is Cursor's own command line, needs a signed-in account, and prints after a heading one model per line: only the id, no name. `*` and `(default)` mark the default and are not part of the id. On Windows the command can be on the path of PowerShell and not on that of Git Bash: try both before you report the client as not compared. Without it ask the person to read the ids in Cursor.
- **Claude Code**: no command lists the models. Ask the person which of fable, opus, sonnet and haiku the `/model` picker offers.

When neither the command nor the person can tell, stop for that client and report it. Do not guess.

## Propose

For each agent and specialist take the first family of its tier that the client has, that is available and that `modelExclusions` does not name for this client. Go down the order only, never up, and never to a family that is not in it: a model of another maker is used only when the person names it.

- **Claude**: the model is the family name: fable, opus, sonnet or haiku.
- **Cursor**: the model is an id copied from the list, character by character. Never derive an id from another one; the forms differ between generations. Take the newest generation of the family. Where the id has an effort, suggest high for the tiers judgement and build and medium for routine. Do not suggest a fast or thinking form, extra high or max unless the person asks. Use an id without options in brackets.
- **Nothing in the order is available**: the model is inherit, so the agent runs on the main model of the client.

A model the person chose before stays the proposal while it is available. Say when a higher family of the order has become available.

Show one table for each client: agent, tier, model, and the reason when it is not the first family of the tier. Show every label the list gives a proposed model, for example about data retention, and ask whether the workspace may use it. A family the person rules out goes into `modelExclusions` with the reason. The person approves the table before anything is written.

## Apply

Write only these:

- `models` and `modelExclusions` in `.engineering/profile.json`;
- line 4 of `.claude/agents/gm-*.md`: `model: <model>`, in place of the line that is there;
- line 4 of `.cursor/agents/gm-*.md`: `model: <id>`, as a new line after the description or in place of the model line that is there. For inherit there is no such line;
- the model line of the specialists, in the same place.

The value has no quotes, is in lower case and has no options: Cursor ignores a quoted value and runs another model without saying so. Change no other line. An agent file named in `agentOverrides` belongs to the workspace: it gets the same line, and the person sees it in the table. Never write client settings or user settings.

Then run the check in `.engineering/REFRESH.md`. It prints a `model:` line for each agent file that has a model, also for overrides and specialists; each must agree with `models` in the profile, and nothing may be reported as `differs`.

## Check

A client can run another model without an error: a plan limit, a restriction by an administrator, an id it does not know. What an agent says about its own model is no evidence. Ask the person to look, and wait for the answer:

- Start the client again in the root of the Feature that holds the new files.
- Choose a main model that none of the checked agents has, so that a fallback to it shows.
- Start one agent for each different model, and every specialist, without naming a model when starting it. In Claude Code CLAUDE_CODE_SUBAGENT_MODEL_FORCE must not be set.
- Cursor: read the model on the task card of the agent, or in the usage dashboard, which is the better evidence. With the person's own Anthropic API key every agent stays on the main model: these are not checked, with that reason.
- Claude Code: run `/tasks` while the agent runs. A notice about a switched model at the start of its report means that another model ran.

Record in `modelCheck`, for each client, where the list came from, the date, and one outcome for each agent:

- **expected-ran**: only the person's answer gives this. An agent with the same model as one that was looked at is not checked.
- **another-ran**: name the model that ran in the note. Do not go on as if the choice worked; propose the next model.
- **not-checked**: with the reason.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
