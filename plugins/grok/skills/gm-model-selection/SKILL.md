---
name: gm-model-selection
description: "Choose the model of each agent from what the clients offer now, highest first, and record who checked it."
user-invocable: false
---

# Choose the model of each agent from what the clients offer now, highest first, and record who checked it.

**Owns:** model selection. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

The foundation names an order of model families, never a model id. `<foundation>/models.json` has the tiers, each with its families from the highest down, and the clients that have a family. The `tier` in `<foundation>/agents/<id>.json` puts a role in a tier; a specialist has the tier of the role it extends. The workspace chooses the exact model and owns the choice: `models` in `.engineering/profile.json`. The workflows pass the model when they start an agent, so no agent file of the plugin is changed. A call takes one model and has no list of fallbacks, so the fallback is chosen here.

Work in a GrayMoon Feature. Do this for grok only. Never change the models, the exclusions or the check of another client in the profile: its own role files would keep the old model.

## Find out

Establish what is available now. Never take it from memory, from an earlier list or from this file.

- **Cursor**: run `agent models`, or `cursor-agent models` where the command has its older name. It is Cursor's own command line, needs a signed-in account, and prints after a heading one model per line: only the id, no name. `*` and `(default)` mark the default and are not part of the id. On Windows the command can be on the path of PowerShell and not on that of Git Bash: try both before you report the client as not compared. Without it ask the person to read the ids in Cursor.
- **Grok Build**: the foundation orders no model families for it yet. Ask the person which model each role gets, as the name that the tool `Task` accepts; the ids that `grok models` prints are other names. A role nobody names a model for gets inherit.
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

- `models.grok`, and the entries of `modelExclusions` for grok, in `.engineering/profile.json`.

Write no agent file: this version does not say where a workspace keeps role files of its own for Grok Build.

The value has no quotes, is in lower case and has no options. Never change a file of the plugin. Never write client settings or user settings.

Then read `models.grok` in the profile again; it must agree with the approved table.

## Check

A client can run another model without an error: a plan limit, a restriction by an administrator, an id it does not know. What an agent says about its own model is no evidence. No method is known in Grok Build in this version to see which model a role ran on. Tell the person that no model was checked, and do not ask them to look.

Record in `modelCheck.grok` the source `person`, the date, and for each agent the outcome **not-checked** with this reason. Never record another outcome.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
