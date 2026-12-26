# Workspace profile

`.engineering/profile.json` holds the choices of one workspace. It is workspace-owned and written by hand from `<foundation>/templates/profile.json`, against `<foundation>/schemas/profile.schema.json`. The reviewer checks it; no code does. A person approves it. It grants no permission.

The files of the plugin are the same in every workspace and never edited. Grok Build has one release of the plugin for the person, not one for each workspace. A workflow stops when the profile names another version than the installed one. Everything specific is in the profile and in workspace-owned files.

| Field | Content |
|---|---|
| foundation | Version of the plugin, and the commit it was installed from |
| repositories | Name, reference flag and revision of every repository at the time of the analysis, for information. The foundation's source repository is listed and treated like any other when it is a repository of the workspace; only a temporary foundation checkout used for an update is left out |
| providers | The clients this workspace uses. This package serves grok only |
| optionalSkills | The conditional skills in use: gm-native-aot, gm-dotnet11, gm-tracker. All are in the plugin; one that is not listed is not used |
| tracker | local, github, jira, azure-devops or other. An external tracker needs gm-tracker in optionalSkills and actual permissions |
| domains | The documentation map: id, owner (a repository or `$workspace`), architecture document (path in the owner), evidence |
| customSkills | Workspace skills: id (`workspace-*`), responsibility, domain, output, evidence |
| specializations | Specialist agents: id, base role, additional skills, activation, gates, evidence |
| agentOverrides | Base agent files the workspace has taken over, each with a reason |
| models | Per client, the model chosen for each agent and specialist; `reason` when it is not the first family of its tier |
| modelExclusions | Model families this workspace does not use in a client, each with a reason |
| modelCheck | Per client: where the list of models came from, the date, and for each agent whether a person saw the expected model run |
| workflowExtensions | Additional workflow steps |
| instructionMigration | One disposition per existing instruction file, and how far it was carried out |
| analysis | What was covered, what is missing, whether the audits were reviewed |
| autonomyPolicy | See git-autonomy.md |

The client names are claude, cursor, grok (Grok Build) and codex (Codex). `providers`, `models`, `modelExclusions` and `modelCheck` accept these four and no other. The roles for grok are in this package. The foundation orders no model families for grok and codex yet: the profile records the model a person named for each agent. agentOverrides has no path for them yet.

The assessment is its own file, `.engineering/workspace-assessment.json`: see workspace-assessment.md.

Set analysis.status to reviewed only after the repositories were analysed and the result was reviewed. List every repository in coverage, and what could not be seen in gaps.

A revision that is not on a remote branch may be recorded for `repositories` and `foundation`. The report of the refresh says so, because nobody else can fetch it.

## Models

The foundation orders model families per role and names no model id: `<foundation>/models.json` has the tiers and `tier` in `<foundation>/agents/<id>.json` puts a role in one. An agent of the plugin has no model of its own (`model: inherit`). The workspace chooses from what its clients offer, with the skill gm-model-selection, at bootstrap, at every new release and whenever a person runs /gm-models. `models` lists every base agent and specialist for each client in `providers`; the workflows pass it when they start the agent. An agent started by hand, without a model, runs on the main model of the session. The choice is committed, so it is the same for everybody who works in the workspace.

A fallback is chosen when the profile is written. What a client does later with a model it cannot run is its own behaviour. No method is known in Grok Build in this version to see which model ran, so modelCheck records not-checked.

## Specialist agents

A specialist is a base role with more knowledge, never with more permission. This version has no template and no decided place for the file of a specialist in Grok Build: propose none and write none. A workflow in Grok Build stops at its start when one of its extensions names a specialist. The rest of this section is about a specialist that another client of the workspace has. A specialist has the tier of its base role, is listed in `models`, and gets its model in line 4. The id of a specialist is not the id of a base role. Record it in specializations; the file holds the instructions, the profile holds why it exists and which gates it owns. The file repeats activation (as the description), gates and evidence of that entry: when the entry changes, the file changes in the same proposal. Every skill in optionalSkills except gm-tracker needs a specialist that has it.

## Agent overrides

To give a base agent further exact read-only MCP tool names or an additional skill (gm-tracker for the integrator), a workspace takes over its file and names the path in agentOverrides with the reason. This version has no decided place for such a file in Grok Build: write none. A workflow in Grok Build stops at its start when agentOverrides names a role it starts, also when the file is for another client. The workspace owns the copy: a new release does not change it, so compare it with the new base agent then. Check that a tool is really read-only before giving it to a read-only role; a name is not a permission boundary. Another model is not a reason for an override: it belongs in `models`. An overridden file still gets its model line from there.

## Workflow extensions

An extension names workflow, id, after (an existing step), role, skill (one the role has), reason and, where needed, requiresHuman. The workflow files stay unchanged: the entrypoint inserts the steps when a workflow is read. An extension adds a step and never replaces a mandatory gate. Place a verification before integration; a step after integrate, verify-receipts, close or evaluate is marked postDelivery and cannot be a required gate.

## Workspace skills

Prefer an existing skill plus a specialist. A workspace skill needs a responsibility that no entry in skill-ownership.json has. This version does not say where its file goes for Grok Build: write none there. For another client it has name, a quoted description of when to use it and `user-invocable: false` in the front matter, then what it owns, its domain, its evidence and the instructions.

## Existing instruction files

One disposition per file: owner, path, action (retain, consolidate, project, retire, defer) and reason, with destinationOwner and destinationPath for consolidate and project. Files of reference repositories are retained or deferred. Defer is the default and decides nothing. The profile records the plan; carrying it out is separate approved work. When a refresh finds an instruction file without an entry, it proposes one with an action, and the person decides at approve.

The optional `state` says how far the plan was carried out: planned, partly-done or done. A refresh, or the work that carries the plan out, sets it from the files as they are. Without it nothing was carried out or checked. An entry that is first recorded when the work is already done gets `state` done. An entry for a file the agent may not read has no `state`. The plan stays in action, reason and destination.

| Action | done | partly-done |
|---|---|---|
| retain | The file was checked in this refresh and its content is right | The file stays, but has wrong or outdated content |
| consolidate | The destination holds the content, and this file no longer repeats it unless it is the destination itself | Part of the content was moved, or the old copy is still there |
| project | The file is only a reference to its source or a verified projection of it, with client-only syntax | Part of it still repeats or contradicts the source |
| retire | The file is gone, and what had to be preserved is preserved | Only one of the two is true |
| defer | Not used: nothing was decided, so there is no `state` | Not used |

`planned` means that nothing was carried out; for retain, that the file was not checked yet. `reason` of a partly-done entry names what is still open or wrong. See instruction-ownership.md.
