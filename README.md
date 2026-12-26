# GrayMoon.Engineering

**Understand. Specialise. Engineer. Deliver.**

A reusable, self-specialising foundation for specification-driven, autonomous multi-repository engineering.

Maintainer: **Matt Janda** (Matt.janda.Kingston@gmail.com).

GrayMoon.Engineering is a plugin for Claude Code and Grok Build (preview), or a temporary reference repository whose files are copied into a workspace. It is not a runtime product dependency. It discovers a workspace using GrayMoon MCP, CodeGraph where available, current architecture, source and configuration. It delivers a self-contained engineering profile with independent agents, selected skills, native client configurations and evidence-based workflows.

## Getting started

| Your workspace | Use |
|---|---|
| New, Claude Code only | The [Claude Code plugin](#install-the-claude-code-plugin) (preview) |
| To try in Grok Build | The [Grok Build plugin](#install-in-grok-build) (preview, without bootstrap) |
| Uses Cursor, or already has the copied files in `.engineering/` | The [copied foundation](#copied-foundation) |

## Install the Claude Code plugin

A preview. There is nothing to deploy: Claude Code installs the plugin from this GitHub repository, and the workspace pins one commit of it. No prompt has to be pasted and no foundation checkout is needed.

You need Claude Code, Git, a GrayMoon workspace and GrayMoon MCP. CodeGraph is optional.

1. Create a GrayMoon Feature for the setup and open a terminal in its root, the folder with `graymoon.json`.
2. Get the full commit hash of the release you want. Until the plugin is on `main` that is the head of `engineering`:

   ```sh
   git ls-remote https://github.com/Jandini/GrayMoon.Engineering.git refs/heads/engineering
   ```

3. Install that commit for the workspace. Put the hash in place of `COMMIT`. The part after `@` is the marketplace name in [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json) of that commit; it changes with each version.

   ```sh
   claude plugin marketplace add "https://github.com/Jandini/GrayMoon.Engineering.git#COMMIT" --scope project
   claude plugin install gm-engineer@gm-engineer-0-4-0 --scope project
   ```

   This writes the pin to `.claude/settings.json` of the workspace. Use a tag or the full hash, not a branch, so that every Feature keeps the release it was approved with.

4. Start `claude` in the same folder, trust it when asked, and run `/gm-bootstrap`. It discovers the workspace and proposes a profile, an assessment, specialists, models and one read permission. It writes nothing before you approve.
5. Review and commit the Feature. Everybody else who works in the workspace runs step 3 once, with the same hash.

Then use `/gm-develop`, `/gm-fix`, `/gm-status` and the other entrypoints. `/gm-models` chooses the models again.

Not available yet: a procedure for a newer release, a move from the copied files to the plugin, and a package for Codex or for Cursor. `/gm-bootstrap` stops when it finds the copied files.

Not tested yet in Claude Code: `/gm-bootstrap` from start to end, the read rule from the settings of a trusted folder, every workflow other than `/gm-status`, and version 0.4.0 as a whole. Version 0.3.4 is the one that was installed and used.

## Install in Grok Build

A preview, made for testing. Grok Build installs the plugin `gm-engineer` for you, not for one workspace: one release for the whole machine. Version 0.4.0 is on the branch `engineering` and has no tag yet, so today you install it at a full commit hash. A tag can be used once the release is tagged.

What was checked, all in Grok Build 2.0.25 on Windows:

- `grok plugin validate` accepts the package.
- Version 0.4.0 installs from a local checkout of this repository (2026-12-26). `grok inspect --json` then lists the plugin with 46 skills and 14 roles named `gm-engineer:gm-<role>`, none twice, and the installed files are the Grok Build package.
- Its parts were tried before with a small test plugin from a local folder, in headless runs (`grok --prompt-file`) that use the background process of Grok Build.

Not verified yet:

- Installing from GitHub at a commit.
- Any workflow of this version, `/gm-status` included.
- An interactive session, its slash menu and its approval questions, and a run without the background process. There the folder variable in a role file, and the MCP tools of a role with a tools line, may behave differently.

Known not to work: adding this repository by its GitHub address when `grok plugin marketplace list` already shows that address for an older release. Grok Build takes that entry from what Claude Code recorded and answers `Marketplace source already configured`. On such a machine use a local checkout of the commit as the source in step 2: `grok plugin marketplace add PATH`, with the folder of the checkout in place of `PATH`.

You need Grok Build, Git, a GrayMoon workspace and GrayMoon MCP in Grok Build. CodeGraph is optional; the roles can use it only when Grok Build has its MCP server. Grok Build also takes the MCP servers that Claude Code has for the user, so on a machine with both nothing has to be registered twice. Claude Code is not needed.

1. Get the full commit hash:

   ```sh
   git ls-remote https://github.com/Jandini/GrayMoon.Engineering.git refs/heads/engineering
   ```

   The Grok Build package is on `engineering` from the commit that merged pull request 4 on; before that the branch holds no Grok package, and Grok Build would take the Claude Code index and install the wrong package under the same name.

2. Add the marketplace at that commit and install the plugin. Put the hash in place of `COMMIT`. Without `--trust` the install stops and only shows the source.

   ```sh
   grok plugin marketplace add https://github.com/Jandini/GrayMoon.Engineering.git --git-ref COMMIT
   grok plugin install gm-engineer --trust
   ```

3. Check that it loaded:

   ```sh
   grok plugin list
   grok plugin details gm-engineer
   grok inspect --json
   ```

   The version is 0.4.0, and `grok inspect --json` should list 46 skills and 14 roles from the plugin `gm-engineer`. The Claude Code package has the same name, version and numbers, and no output of these commands is known that names the folder the package came from. So also start `grok` and run `/gm-engineer:gm-bootstrap`: the right package answers that bootstrap is not available in Grok Build in this version, and stops. When it starts to discover the workspace instead, it is the Claude Code package: stop it, approve nothing, remove the plugin and the marketplace as described below, and begin again with a later commit.

4. Prepare the workspace by hand, because bootstrap is not available. Create a GrayMoon Feature for the test and change `.engineering/profile.json` there by hand, or write it from [the template](plugins/grok/foundation/templates/profile.json) as [profile.md](plugins/grok/foundation/docs/profile.md) describes:

   - `foundation.version` is `0.4.0`. With another version, or without a profile, every workflow stops at its first check. The same file is read by the Claude Code plugin, so an older release of it stops in this Feature.
   - `providers` has `grok`.
   - `models.grok` has an entry for each of the 14 roles. A workflow stops at a role without one. The template has the whole block with every role on `inherit`, the model of your session: copy it from there into an existing profile. Another model is the name that the tool `Task` of Grok Build accepts, not the id that `grok models` prints.
   - A workflow stops at its start when `agentOverrides` names a role it starts, also for another client, or when `workflowExtensions` gives it a step with a specialist role. Grok Build has neither in this version.

5. Start `grok` in the root of the Feature, the folder with `graymoon.json`, trust the folder when asked, and run `/gm-status`. When another plugin has a command with the same name, run `/gm-engineer:gm-status`.

Grok Build also reads the role files a workspace has in `.claude/agents/`, and lists them under their short names, `gm-spec-reviewer` beside `gm-engineer:gm-spec-reviewer`. The workflows start the roles of the plugin by the long name.

To remove it, uninstall the plugin and remove the marketplace by the name that the list shows:

```sh
grok plugin uninstall gm-engineer
grok plugin marketplace list
grok plugin marketplace remove NAME
```

The name `gm-engineer` stays under `[plugins] enabled` in `~/.grok/config.toml`. Delete it there by hand if you want.

### What Grok Build enforces for a role

| Role | Cannot write files | Cannot call a GrayMoon tool that commits, pushes or merges |
|---|---|---|
| Explorer, architect, planner, the three reviewers, evaluator, context manager, research specialist | Enforced by the tools line of the role | Not enforced. Only the instruction in the role's file |
| Test engineer | Not enforced. It needs a shell, and its file tells it to edit no product file | Not enforced |
| Lead, developer, documentation steward, integrator | They may write | Not enforced |

A workflow reads the state of the repositories before and after each role of the first row, and stops when one has a new commit or more changed files. That check finds a change afterwards; it prevents nothing, and it does not see a push, a merge or a pull request. GrayMoon itself still needs a work authorization that a person approved for a commit or a push, and decides about each merge. That authorization is for the Feature and not for one role.

Not available in Grok Build yet: `/gm-bootstrap`, a workspace's own specialists, role overrides and skills in the workflows, an order of model families, and a way to see which model a role ran on. The research specialist has no web search there, because its tools line gives it none.

## Copied foundation

For Cursor, and for a workspace that already has the files. Only this way needs the two prompts below.

1. In GrayMoon, add [GrayMoon.Engineering](https://github.com/Jandini/GrayMoon.Engineering) to your existing workspace as a reference repository and restore the checkout. The workspace repository and each managed repository remain independent Git repositories.
2. Open Claude Code or Cursor at the **workspace root** (the directory containing `graymoon.json`), not inside an individual product repository or the foundation. Make GrayMoon MCP available; use the existing workspace CodeGraph when available.
3. Paste the bootstrap prompt below into the client. No prior engineering configuration is required.
4. Review the proposed profile, documentation audit, permissions and the paths that will be created. Explicitly approve the copy when satisfied.
5. Restart the client; validate the actual integrations using [acceptance scenarios](docs/acceptance.md). Use `/gm-develop`, `/gm-batch`, `/gm-status`, `/gm-resume`, `/gm-refresh` or `/gm-deliver` where supported. `/gm-models` chooses the models of the agents again at any time.
6. Later, to adopt a newer foundation, use the update prompt below.

<details>
<summary>Bootstrap prompt and update prompt</summary>

### Bootstrap prompt - copy and paste

```text
Execute GrayMoon.Engineering/BOOTSTRAP.md from the current
GrayMoon workspace root. If the foundation checkout uses a
different directory name, locate it by repository identity in
graymoon.json or GrayMoon MCP.

Treat GrayMoon.Engineering as a temporary reference repository,
not part of the product. Discover the workspace and every
managed repository using GrayMoon MCP and graymoon.json.
The root repository and managed repositories are independent
Git checkouts. Do not create or use Git submodules.

Use the existing workspace CodeGraph for fast code discovery
where available; verify important findings against actual
source code, configuration and existing documentation.

Select and specialise the foundation's non-overlapping skills,
agents, models, workflows and quality gates for this workspace.
Respect actual framework versions, Native AOT targets,
repository boundaries and existing issue-tracker conventions.

Find out which models Claude Code and Cursor really offer me now.
Give each role the highest available model of its order: Fable
first for architects and reviewers, with fallbacks down to
Sonnet, Haiku or, in Cursor, Grok. Never guess a model id. Show
me the choice for each agent with the profile.

Audit all existing AGENTS.md, CLAUDE.md, GEMINI.md, Cursor rules,
other client instructions and existing skills in the workspace
and every managed repository. Detect duplicate, divergent,
contradictory and obsolete guidance. Propose one canonical
shared policy in the workspace and one concise local instruction
source per repository, with verified thin client entrypoints.
Preserve standalone repository operation and genuine local rules.
Audit existing specifications, designs, prompts and architecture
documents. Propose reconciliation into the owning repositories,
with cross-repository architecture in the workspace repository.
Do not delete or rewrite existing instructions without a reviewed
migration plan and separate approval.
Perform a comprehensive workspace engineering assessment: architecture,
repository boundaries, instructions, documentation, build/CI,
dependencies, testing, AI readiness, parallel delivery and governance.
Preserve what works. Produce evidence-backed, prioritized improvement
proposals with benefits, effort, risk, dependencies and coverage gaps.

Review existing Git, branching, worktree, commit, push, publishing, PR,
integration and cleanup rules. Recommend GrayMoon work authorizations
instead of repeated approvals where appropriate. Assess redundant Git/CI
activity and missing GrayMoon MCP capabilities. Preserve protections,
configured authorship, independent histories, CI and separate destructive
cleanup approval. Do not silently weaken existing rules. Default to
interactive until migration and runtime enforcement are reviewed.

Support parallel feature worktrees, isolated working documents,
independent verification and Clean Delivery.

Prepare a self-contained engineering profile for Claude Code
and Cursor that continues to work after the foundation is removed.
Present the assessment and improvement backlog, proposed autonomy policy,
legacy Git rule migration, repository coverage, proposed files, permissions,
documentation dispositions, unresolved decisions and the exact profile
with its hash.

Stop for my explicit approval before copying anything. Do not
modify product source, remove documents, commit, push or merge
during bootstrap discovery.
```

### Update prompt - copy and paste

For a workspace that already has the profile and should adopt a newer foundation. When it has `.engineering/` files but no `.engineering/manifest.json`, write REPLACE.md instead of UPDATE.md in the prompt. First add GrayMoon.Engineering to the workspace again as a reference repository, at the revision you want, and create a GrayMoon Feature for the update. Open the client at the root of that Feature and paste the prompt.

```text
Execute GrayMoon.Engineering/UPDATE.md from the root of the
current GrayMoon Feature. Use the UPDATE.md of the foundation
checkout, not the installed copy in .engineering/. If the
foundation checkout uses a different directory name, locate it
by repository identity in graymoon.json or GrayMoon MCP.

Work only in this Feature, never in the main checkouts. Take
the paths to keep from agentOverrides in .engineering/profile.json.
Follow the steps in their order and run the commands as written.

Run the check of step 1 first. When it does not end with "ready",
stop, write nothing and report what it printed.

Show me the plan of step 2: every file that is added, replaced,
removed or kept. Stop for my explicit approval before writing
anything.

After the write and the verification, bring the workspace's own
files along: the foundation version and revision in profile.json,
the kept agents and the specialists.

Find out which models each client in the profile offers me now,
and propose the highest available one of each role's order, with
its fallbacks. Never invent a model id. Write the models only
after I approve them. Then ask me to check in each client which
model the agents ran on, and wait for my answer.
Report one outcome for each agent: the expected model ran,
another model ran, or not checked. Never count an unchecked
agent as passed.

Review the diff with me at the end. Do not modify product
source or instructions written by people. Do not commit, push
or merge unless I ask for it, and then only through GrayMoon.
```

</details>

### Workspace layout - no Git submodules

```text
My.Workspace/                     # Independent workspace Git repository
  .git/
  graymoon.json                   # GrayMoon repository manifest
  Product.A/                     # Independent managed Git repository
  Product.B/                     # Independent managed Git repository
  GrayMoon.Engineering/           # Temporary GrayMoon reference repository
  .engineering/                  # Delivered after approved bootstrap
  .claude/                       # Native client configuration
  .cursor/                       # Native client configuration
```

GrayMoon manages repository restoration, dependency ordering and feature worktrees through its own manifest and MCP. There is **no requirement for Git submodules, `.gitmodules`, gitlinks, recursive submodule checkout or a monorepo**. Do not convert independent repositories to submodules. Existing unrelated submodules in a product repository, if any, are outside foundation management. Third-party reference snapshots are ordinary files, not submodules.

The installed profile operates without this checkout. Installation is a file copy that Git verifies; nothing from the foundation runs in the workspace. Git, GrayMoon MCP, optional CodeGraph and the native client remain external prerequisites. No tool permissions are silently granted.

## Existing workspaces: consolidate instructions, not repositories

For established workspaces with years of duplicated agent files, client-specific rule drift and old working documents, bootstrap performs a read-only instruction and documentation audit. Shared policy lives once in the workspace; local architecture and concise repository-specific guidance stay with the owning repository. Client-specific instruction files become verified lightweight entrypoints, not independently maintained copies. Standalone repository use, existing permissions, reference repositories and active feature worktrees must remain safe. Review the proposed migration separately before changing existing files. See [Instruction ownership and migration](docs/instruction-ownership.md).

## Workspace assessment and controlled autonomy

Bootstrap includes a ten-area [engineering assessment](docs/workspace-assessment.md), including [Git autonomy and delivery policy](docs/git-autonomy.md). Existing interactive Git restrictions are reviewed, not silently removed. Default is interactive. Where GrayMoon offers it, a person can approve a work authorization on its Agents page: commit and push in one Feature for a limited time. GrayMoon also decides whether a merge waits for the person there or runs under a standing approval the person switched on. Improvements are separately approved work items; no product changes during assessment. Run `/gm-assess` to reassess and `/gm-evaluate` to review effectiveness. Missing GrayMoon MCP operations block affected work rather than justify bypass.

## Models

The foundation names an order of model families for each role, not a model id, because what is available depends on the client and the account.

| Roles | Order |
|---|---|
| Architect, specification, technical and delivery reviewer | Fable, Opus, Sonnet, Haiku, Grok |
| Developer, lead, research specialist | Opus, Sonnet, Haiku, Grok |
| Explorer, planner, test engineer, documentation steward, integrator, evaluator, context manager | Sonnet, Haiku, Grok |

The Grok in this table is the model family, which only Cursor offers in this order; for the harness Grok Build no order exists yet, and a person names the models. Bootstrap, update and `/gm-models` find out what each client offers, propose the highest available model for each agent and write it after a person approved it; `/gm-refresh` only reports a difference. A workspace can exclude a family, for example because of its data retention. A person then checks which model really ran.

## One responsibility, one capability

29 capabilities (26 core, 3 conditional), 14 engineering roles and 16 agent-guided workflow entrypoints. The [skill ownership registry](base/skill-ownership.json) and [catalogue guide](docs/skill-catalogue.md) separate reusable knowledge from workflow commands. Parallel impact and upstream drift share one owner; verification is independent of implementation; permanent architecture belongs to each owning repository. Optional .NET 11, Native AOT and issue-tracker skills activate only when applicable. Workspace-specific skills must provide a distinct, source-backed domain responsibility.

## Credits and upstream engineering foundations

GrayMoon.Engineering adapts established practices rather than installing competing development workflows. Selected upstream files are pinned, retained with their original licence and provenance under [catalogue/upstream](catalogue/upstream), and used as inert references, not auto-discovered skills, executable scripts or native agents. The local capability owns its responsibility; upstream instructions cannot override workspace policy.

| Upstream | Selected contribution | Local capability |
|---|---|---|
| [Superpowers](https://github.com/obra/superpowers) | Brainstorming, planning, test-first development, systematic debugging, independent subagent work, evidence-based verification and skill authoring | Requirements, Planning, TDD, Debug, Code Review, Verification, Skill Authoring |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Specification and requirement consistency analysis | Requirements, Specification Review |
| [Microsoft .NET Skills](https://github.com/dotnet/skills) | Version-aware C#, MSBuild, test runner/evidence, Blazor, Web API, AOT compatibility and .NET 11 process/JSON guidance | .NET, Verification, Native AOT, .NET 11 |
| [Aaronontheweb/dotnet-skills](https://github.com/Aaronontheweb/dotnet-skills) | C# concurrency supplement; no second general .NET/AOT skill | .NET |
| [Usualexpat Claude Plugins](https://github.com/mgpeter/usualexpat-claude-plugins) - **Piotr Wieszyński (mgpeter)** | Risk-aware batch development, context and research, deterministic state, independent test execution and progress monitoring | Detailed mapping below |
| [GrayMoon.Skills](https://github.com/Jandini/GrayMoon.Skills) | Installed GrayMoon operations and recovery | GrayMoon Operations bridge; no duplicated operational skills |
| CodeGraph | Existing workspace symbol/relationship intelligence | Code Intelligence, graph-first source verification |

### Usualexpat: selected high-value contributions

Special thanks to Piotr Wieszyński for the practical Claude engineering plugins and their MIT-licensed source.

| Upstream reference | How the idea is adapted |
|---|---|
| [ue-specs batch runner](https://github.com/mgpeter/usualexpat-claude-plugins/blob/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-specs/agents/batch-runner.md) | Assumption log, risk classification, dependent-task parking, review and rework; high-risk assumptions cannot authorize implementation |
| [Batch workflow guide](https://github.com/mgpeter/usualexpat-claude-plugins/blob/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-specs/skills/batch/references/batch-workflow.md) | Written batch queue, dependency-aware scheduling, bounded concurrency, handoff notes and per-feature gates |
| [spec-status](https://github.com/mgpeter/usualexpat-claude-plugins/blob/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-specs/skills/spec-status/scripts/spec-status.sh) | Defined state order, stale-evidence and approval checks by reviewers, extended to multi-repo clean delivery |
| [Context Manager](https://github.com/mgpeter/usualexpat-claude-plugins/blob/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-agents/agents/context-manager.md) and [Context Fetcher](https://github.com/mgpeter/usualexpat-claude-plugins/blob/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-specs/agents/context-fetcher.md) | One Context Manager role, selective retrieval and source-linked handoffs |
| [Research](https://github.com/mgpeter/usualexpat-claude-plugins/blob/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-agents/agents/research.md) | Version-specific SDK Research Specialist with official-source evidence |
| [Test Runner](https://github.com/mgpeter/usualexpat-claude-plugins/blob/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-specs/agents/test-runner.md) | Independent verification role that reports failures without editing the implementation |
| [ue-workflows](https://github.com/mgpeter/usualexpat-claude-plugins/tree/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-workflows) | Progress reporting from the work-item record; live Claude-specific UI mod remains optional |
| [ue-specs](https://github.com/mgpeter/usualexpat-claude-plugins/tree/6365e0ce1050c9df8b523ecdcfa07144e1eac3a9/plugins/ue-specs) | Defined lifecycle and persistent execution context |

See [pinned Usualexpat snapshots and provenance](catalogue/upstream/usualexpat/PROVENANCE.md) and [original MIT licence](catalogue/upstream/usualexpat/LICENSE), copyright (c) 2026 Piotr Wieszyński. Generic architect/reviewer/debugger prompts, direct Git orchestration, unconditional high-risk assumptions, Herdr dependence and competing spec lifecycle are deliberately not adopted.

## Architecture and lifecycle

- `base/`: portable policies, capability ownership, roles and workflows.
- `bootstrap/`: graph-first discovery, documentation audit and specialization.
- `catalogue/`: pinned upstream provenance and non-active reference snapshots.
- `providers/`: native projection and actual permission verification.
- `schemas/`, `templates/`, `evaluations/`: data contracts, work documents and evaluation scenarios.
- `scripts/`: the build that checks the sources and renders the delivered tree.
- `dist/`: exactly what a workspace receives, with `manifest.json` holding the Git blob hash of every file.
- `tools/`, `tests/`: the earlier Python implementation, reference only.

The work item is independent of Jira/GitHub or any ID naming convention. Each feature has independent working documents and a handoff note. Permanent knowledge is reconciled in the owning repository; no work is reported as delivered until all required integration receipts and documentation retention are verified.

For work on the foundation itself, with the .NET 10 SDK or later, Git and bash (on Windows the one of Git for Windows): `dotnet run scripts/build.cs` checks everything, `dotnet run scripts/build.cs -- --write` renders `dist/` again, and `dotnet run scripts/build.cs -- --negative` proves that broken sources fail.

The build checks the foundation, not a workspace. It is not an agent scheduler, CI oracle or authentication system. Approval authenticity, actual permission enforcement, client discovery, real native publish and GrayMoon/CodeGraph integration must be verified using the [acceptance scenarios](docs/acceptance.md). Use [REFRESH.md](REFRESH.md) to evolve a workspace, [UPDATE.md](UPDATE.md) to adopt upstream changes safely, and [REPLACE.md](REPLACE.md) once for an installation from before the manifest. See [NOTICE.md](NOTICE.md) for attribution and licensing.
