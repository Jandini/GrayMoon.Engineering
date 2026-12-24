# Workspace profile

`.engineering/profile.json` holds the choices of one workspace. It is workspace-owned and written by hand from `.engineering/templates/profile.json`, against `.engineering/schemas/profile.schema.json`. The reviewer checks it; no code does. A person approves it. It grants no permission.

Managed files (listed in `.engineering/manifest.json`) are the same in every workspace and never edited there. Everything specific is in the profile and in workspace-owned files.

| Field | Content |
|---|---|
| foundation | Version and Git revision of the foundation that was installed |
| repositories | Name, reference flag and revision of every repository at the time of the analysis, for information |
| providers | The clients this workspace uses. Both provider trees are always installed |
| optionalSkills | The conditional skills in use: gm-native-aot, gm-dotnet11, gm-tracker. All are installed; one that is not listed is not used |
| tracker | local, github, jira, azure-devops or other. An external tracker needs gm-tracker in optionalSkills and actual permissions |
| domains | The documentation map: id, owner (a repository or `$workspace`), architecture document (path in the owner), evidence |
| customSkills | Workspace skills: id (`workspace-*`), responsibility, domain, output, evidence |
| specializations | Specialist agents: id, base role, additional skills, activation, gates, evidence |
| agentOverrides | Base agent files the workspace has taken over, each with a reason |
| workflowExtensions | Additional workflow steps |
| instructionMigration | One disposition per existing instruction file |
| analysis | What was covered, what is missing, whether the audits were reviewed |
| autonomyPolicy | See git-autonomy.md |

The assessment is its own file, `.engineering/workspace-assessment.json`: see workspace-assessment.md.

Set analysis.status to reviewed only after the repositories were analysed and the result was reviewed. List every repository in coverage, and what could not be seen in gaps.

## Specialist agents

A specialist is a base role with more knowledge, never with more permission. Write `.claude/agents/gm-<id>.md` and `.cursor/agents/gm-<id>.md` from the templates in `.engineering/templates/agents/`, copying the instructions, tools line and permission intent of the base role. The Claude file names the model of the specialist: opus, sonnet, haiku, inherit or another model Claude accepts. The `model:` line of the Cursor file follows from it: the id that `.engineering/models.json` has for that model; no line for inherit; and when the table has no entry for the model, an id the workspace chooses, verified with the client first. A person confirms every id in the check of the Cursor models at installation and update (`.engineering/UPDATE.md`). The id of a specialist is not the id of a base role. Record it in specializations; the file holds the instructions, the profile holds why it exists and which gates it owns. Every skill in optionalSkills except gm-tracker needs a specialist that has it.

## Agent overrides

To give a base agent another model, further exact read-only MCP tool names or an additional skill (gm-tracker for the integrator), edit its installed file and name the path in agentOverrides with the reason. The workspace then owns the file: verification and updates skip it and report it. Check that a tool is really read-only before giving it to a read-only role; a name is not a permission boundary. A Cursor agent file names a Cursor model id, not opus or sonnet. Before using an id that is not in `.engineering/models.json`, a person starts an agent with it in Cursor and reads in the Cursor interface which model ran: Cursor may use another model without an error when it does not accept the id.

## Workflow extensions

An extension names workflow, id, after (an existing step), role, skill (one the role has), reason and, where needed, requiresHuman. The workflow files stay unchanged: the entrypoint inserts the steps when a workflow is read. An extension adds a step and never replaces a mandatory gate. Place a verification before integration; a step after integrate, verify-receipts, close or evaluate is marked postDelivery and cannot be a required gate.

## Workspace skills

Prefer an existing skill plus a specialist. A workspace skill needs a responsibility that no entry in skill-ownership.json has. Write `.claude/skills/workspace-<name>/SKILL.md` and the same for Cursor, with name, a quoted description of when to use it and `user-invocable: false` in the front matter, then what it owns, its domain, its evidence and the instructions.

## Existing instruction files

One disposition per file: owner, path, action (retain, consolidate, project, retire, defer) and reason, with destinationOwner and destinationPath for consolidate and project. Files of reference repositories are retained or deferred. Defer is the default and decides nothing. The profile records the plan; carrying it out is separate approved work. See instruction-ownership.md.
