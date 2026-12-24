# TODO: Plugin-based GrayMoon.Engineering with portable workspace specialization

**Status:** The full plugin was approved by the maintainer on 2026-12-24, against the recommendation of section 0. The Claude Code package is built as a preview; Cursor, Codex, updates and migration are open. See "Decisions and progress".  
**Date:** 2026-12-24  
**Reviewed:** 2026-12-24 against foundation 0.3.4 (`engineering`, commit ad8913f) and the GrayMoon workspace's own installation, which is still 0.3.0  
**Target:** `engineering` branch  
**Scope:** Claude Code, Cursor and OpenAI Codex as first-class targets; provider-neutral foundation for future harnesses.

## Decisions and progress

This section is newer than the rest of the document and prevails where they differ.

### Decided by the maintainer on 2026-12-24

| Decision (section 10) | Result |
|---|---|
| 12, scope | The full plugin of sections 3 to 9 |
| 2 and 9, pin in Claude Code | An exact pin, committed in `.claude/settings.json` at project scope: a marketplace name for each release, with a full commit hash |
| 7, models | They stay in the committed profile. The workflows pass them when they start an agent |

### Followed from the facts, not asked

- 8: Claude Code needs no generated files in a Feature. Cursor and Codex are not examined.
- 10: the entrypoints keep their names. `/gm-develop` works for a skill of a plugin as long as nothing else has the name.
- 5: GrayMoon.Engineering holds its own package, rendered from its sources.
- 11, in part: the commit hash of the pin stands for the content. What a reviewer records as proof is not described yet.

### Tested with Claude Code 2.1.358 on Windows

- Two project folders on one machine each had only their own release enabled when the marketplace names differ. With one shared name the second project moved the source for both.
- Installing from GitHub at a full commit hash works (tried with GrayMoon.Skills). A `file://` source is refused.
- Agents of a plugin and of a workspace preload skills of the plugin, by short and by full name. A model passed at the start of an agent is used.
- Reading documents of a plugin is refused in an unattended session without a read rule, also from the installed copy. One rule with `~` allows it for the session and its agents, given on the command line. The same rule in the settings of a folder nobody trusted is ignored.
- This plugin installs from GitHub at commit 9fab6cf with the commands of the README, and the installed files are the ones of `plugins/claude/`.
- With the rendered plugin, loaded with `--plugin-dir`: `/gm-status` started the lead on the model of the profile, and stopped at once when the profile named another version.

### Open

- [ ] Not tested: two releases in real Git worktrees, the read rule from the settings of a trusted folder, `/gm-bootstrap` from start to end, and every workflow other than `/gm-status`.
- [ ] Adopting a newer release: a procedure for the plugin in place of UPDATE.md.
- [ ] Moving a workspace with copied files to the plugin, and what happens to its overrides and specialists.
- [ ] Cursor and Codex packages. A workspace that uses Cursor as well, as the GrayMoon workspace does, needs `.engineering/` until then.
- [ ] Acceptance scenarios for the plugin; docs/acceptance.md describes copied files and is not in the package.
- [ ] A licence for the package, and the version of the first release that has it.

## 0. Re-evaluation against foundation 0.3.4

**Result:** do not move the methodology that runs into a plugin now. Releases 0.3.1 to 0.3.4 made the committed, installed copy the basis of every review, and a plugin takes that basis away. The one real installation also shows that most of what a plugin could hold for the agents would still be generated in the workspace. The goals of section 1 can be reached with two smaller changes that keep the current design. Sections 3 to 9 stay as the description of the full plugin and are not scheduled.

### What 0.3.1 to 0.3.4 changed for this proposal

1. **Instructions belong to the Feature.** docs/work-items.md, Start: "Roles read the installed instructions of the Feature they work in (its `.engineering`, and `.claude/skills` or `.cursor/skills`), not those of the main checkouts, which can be older." An update is a Feature that is reviewed and tested in its own worktree before it is merged. A plugin is one installation for a machine and a user: an update reaches every open Feature and the main checkout at once, before anybody reviewed it. Section 6 asks to "preserve active feature pins"; no client is known to pin a plugin version per worktree (not verified, and nothing in the pages read on 2026-12-24 says so).
2. **The review rests on Git blob hashes of files in the Feature.** validate compares "file by file and hash by hash", a changed managed file is a fail, and `verify` prints the model of every agent file, since 0.3.2 also of overrides and specialists. The instructions that governed a change are today at a revision of the workspace. In a plugin they are in a cache outside Git, and the profile can only name a version that the client may or may not have loaded.
3. **The instructions name each other by workspace path.** Skills, workflows and agents say `.engineering/docs/work-items.md`, `.engineering/REFRESH.md`, `.engineering/models.json`, and `scripts/build.cs` checks those references (0.3.4 added negative cases for them). In a plugin each of these paths is different per client, so every reference and its check has to be rendered per client.
4. **Agents cannot stay in the plugin.** In the GrayMoon workspace every one of the 14 agents has a model line for each client (fable, opus and sonnet are all in use), four base roles are overridden in five files, and there are three specialists. A plugin's agent files cannot be edited, so each of them would be generated into an ignored path, in the workspace root and again in every Feature. The plugin would then deliver skills, workflows and documents only.
5. **Committed models were strengthened, not loosened.** Every `model:` line must agree with `models` in the profile, and gm-model-selection now describes the Cursor command in detail. Local model binding answers a case this workspace does not have: two accounts that offer different models for the same checkout.

### The goals without a plugin that runs

| Goal of section 1 | Smaller change |
|---|---|
| Codex as a third client | A third rendered tree in `dist/` (`.agents/skills/` and `.codex/agents/*.toml`, both to be proven by discovery tests), `codex` in `providers`, the new folders in the `list` helper, and a `neutral`/`pinned` rule for the model and reasoning effort of a TOML agent. Bootstrap, update, verification and review stay as they are |
| The same process on another machine or client | Already true: the installation is committed. Only the models can differ, see decision 7 |
| No temporary foundation checkout | An installer-only plugin: the BOOTSTRAP, UPDATE and REPLACE procedures and `dist/` as its payload, with `F` pointing to the payload. The workspace gets the same committed, verified files as today. Optional, and the only part of this proposal that needs a plugin |
| No copies of generic files in each workspace | Not reached, on purpose: the 228 copied files are what pins a Feature to a version and what the reviewers hash |
| Models per machine | Open (decision 7). Not needed for the two changes above |

### When the full plugin is worth opening again

- A client is shown to load a pinned plugin version per worktree, so that a Feature keeps its instructions.
- GrayMoon can write the ignored projections when it creates a Feature (decision 8).
- More workspaces or more people use the foundation, so that the copies and the update Features cost more than they do for one workspace.

### Recommended order

1. Codex as a rendered tree, with its acceptance scenarios (the Codex list in section 9 applies unchanged, apart from its first item).
2. A proof of concept of the installer-only plugin in one client: can a shell block read the payload from the client's plugin folder with Git alone.
3. Decision 7 on its own, with the facts of point 5.
4. The full plugin only after one of the three conditions above is met.

## 1. Objective and motivating scenario

A developer uses Claude Code on machine A, Cursor on machine B and Codex on machine C. All three open the same GrayMoon workspace at the same revision and must follow the same approved engineering process, project-specific knowledge, quality gates and delivery policy. Each uses its own account, models, native configuration and MCP connections. Changing harness or machine must not require committing configuration churn, re-running the full engineering assessment, maintaining duplicate skills or changing product source.

Keep the successful prompt-driven, self-specialising engineering design: an AI discovers the workspace, understands it, proposes improvements, and generates genuinely useful project-specific skills and specialists. Change the delivery and ownership model, not the engineering methodology. The user should install the reusable engineering plugin and invoke a bootstrap workflow instead of adding a temporary foundation checkout to every workspace.

## 2. Existing baseline and limitations

The current foundation already provides the necessary separation of canonical definitions and provider projections:

- [foundation.json](foundation.json), [base/](base/) and [catalogue/](catalogue/): version 0.3.4, status `workspace-validation-preview`; 26 core and 3 optional capabilities, 14 agent roles and 16 workflows; reusable instructions, policies and upstream knowledge. `providers` lists `claude` and `cursor` only; nothing is rendered for Codex.
- [providers/README.md](providers/README.md) and [dist/](dist/): generated Claude and Cursor skills/agents, Cursor rules and common engineering assets, rendered by `scripts/build.cs` with [dist/manifest.json](dist/manifest.json) holding the Git blob hash of every delivered file (228 files).
- [BOOTSTRAP.md](BOOTSTRAP.md), [UPDATE.md](UPDATE.md), [REPLACE.md](REPLACE.md) and [REFRESH.md](REFRESH.md): approved discovery, file copying, hash verification, updates and refresh. These are procedures an agent reads, with shell blocks that need only Git; there is no bootstrap or update script and no bootstrap workflow among the 16.
- [docs/profile.md](docs/profile.md), [docs/instruction-ownership.md](docs/instruction-ownership.md) and [docs/git-autonomy.md](docs/git-autonomy.md): workspace profile (profileVersion 3), instruction authority and controlled autonomy.

Today bootstrap copies the full distribution into `.engineering/`, `.claude/` and `.cursor/`, and checks that the delivered files are not Git-ignored. It then writes workspace-owned specialists and sets actual provider model lines in native agent definitions. The full foundation can be removed after provisioning, but reusable assets are replicated across workspaces. Per-machine model choices and provider-specific overrides are coupled to the installed workspace files. Plugin distribution should remove this coupling without losing reproducibility or integrity.

Four points of the current design are reversed or touched by this proposal, and each needs its own decision (section 10):

- **Models are committed today, on purpose.** [docs/profile.md](docs/profile.md): "The choice is committed, so it is the same for everybody who works in the workspace." `models` and `modelCheck` are profile fields and line 4 of every agent file repeats the model. This proposal moves the resolved ids and the check to local state. `modelExclusions` is workspace policy and stays shared.
- **Delivered files must not be ignored today, on purpose.** BOOTSTRAP.md stops when Git ignores a target, because an ignore rule "would keep these files out of other checkouts and Features". A Feature is a new worktree: an ignored projection does not exist there until something writes it. Local materialization therefore has to happen for every new Feature, not once for a machine.
- **`.engineering/agents/` and `.engineering/workflows/` are managed paths today** (the base role and workflow definitions, listed in the manifest). Specialists are `.claude/agents/gm-<id>.md` and `.cursor/agents/gm-<id>.md`, workspace skills are `.claude/skills/workspace-<name>/` and the same for Cursor. The layout in section 4 gives `.engineering/agents/` and `.engineering/skills/` a new meaning, so migration must move the old content first.
- **Integrity is proven by the manifest in the workspace today.** REFRESH.md step 6 and UPDATE.md verify the installed files against `.engineering/manifest.json`, and the delivered `.gitattributes` keep the bytes stable. With a plugin there are no managed files in the workspace to verify, so the same proof has to come from the installed package.

Changes of 0.3.1 to 0.3.4 that any form of this proposal must keep: a refresh works in a GrayMoon Feature without a work item and writes nothing in the main checkouts; its files are in `.graymoon/refresh/` (in general `.graymoon/<workflow id>/`) and are never committed: the approved proposal with base revisions and blob hashes, `proposed/`, receipts.txt, the changed files, the patch, the handoff note and `round-<n>/` after a correction; the refresh workflow ends with publish, readiness, integrate and verify-receipts, and validate has the verdicts pass, pass with findings and fail; a correction approved as new hashes keeps the work authorization; `state` of an instructionMigration entry is defined per action and the disposition `done` of a finding has rules for its text and `dependsOn`; the two files of a specialist repeat activation, gates and evidence of its profile entry; the foundation's source repository is a normal repository when the workspace has it. profileVersion is still 3.

## 3. Proposed architecture and ownership

| Layer | Owner | Distribution / persistence |
|---|---|---|
| Reusable engineering foundation | GrayMoon.Engineering | Versioned plugin release, installed in the selected harness outside product Git history |
| Workspace specialization | Workspace team | Committed canonical provider-neutral policy, profile, project skills, specialist definitions, architecture and work-item records |
| Local runtime binding | Individual developer / machine | Git-ignored or external local state; selected harness, resolved models, tool mappings, native projections and machine preferences |
| Operational runtime | GrayMoon MCP and native harness | Existing workspace discovery, context, feature and Git operations, authorization, CI and integration; enforcement at the actual execution boundary |

**Principle:** the repository defines how the project is engineered; the local environment defines how that engineering is executed. A local preference may never weaken approved shared constraints, actual tool permissions, repository protections or required gates.

### 3.1 Plugin-owned assets

- Generic constitution, instructions, reusable skills, agent roles, workflow definitions, templates, schemas, curated references and evaluation scenarios.
- Bootstrap, update/compatibility check, local configure, status/doctor, refresh and migration entrypoints. `/gm-status`, `/gm-refresh`, `/gm-assess` and `/gm-models` exist; bootstrap, update, local configure, doctor and migration are new entrypoints.
- Provider adapters generated from a single canonical source; do not hand-maintain three independent copies of the engineering methodology.
- On-demand skill/reference loading. Do not inject the complete catalogue or all workflows into every conversation.
- Preserve the distinction between generic capability and manually invoked workflow, and keep third-party notices/provenance with redistributed material.

### 3.2 Workspace-owned assets (committed)

- Required foundation version/revision, schema and compatible MCP contract; selected capability IDs and portable workflow requirements.
- Approved workspace-wide policies, engineering constitution additions, quality gates, architecture and dependency boundaries, build/test/CI requirements and documentation ownership.
- Canonical project-specific skills (Agent Skills format where suitable) and specialist agent definitions: purpose, skills, scope, role-based model requirements and logical tool capabilities.
- Approved work-item specifications, plans, decisions, evidence and other durable records as appropriate to existing ownership policies. The evidence files in `.graymoon/` (changed files, patch, the approved proposal of a workflow without a work item) stay uncommitted, as docs/work-items.md says.
- Concise `AGENTS.md` and necessary repository-specific instructions. Shared provider-neutral authority once; a tracked thin provider adapter is acceptable only if genuinely required and contains no user-specific choices.
- No actual account-specific model IDs, local MCP endpoints, executable paths, credentials, client settings or copied generic foundation assets in the committed profile.

### 3.3 Local runtime state (not committed)

- Selected harness(es), local plugin installation scope and resolved package version, account availability and actual per-role model IDs/fallbacks.
- MCP server names, transport configuration, executable paths, account credentials (in native secure storage), CodeGraph availability and local permissions.
- Generated provider-native project skills, specialist agents or role bindings only where the harness needs materialization; generated file manifests, diagnostics, caches, session state and local preferences.
- Never store secrets in a profile or generated Markdown. Use native trust/permission mechanisms; no automatic broad grants, hooks, bypasses or global configuration changes.
- Keep local state machine/user/workspace scoped, with explicit feature-worktree isolation when required. Different users or multiple harnesses on the same machine must not overwrite each other's runtime bindings.

## 4. Candidate layout (illustrative, to validate)

```text
Workspace/                         # independent workspace Git root
  graymoon.json
  AGENTS.md
  .engineering/
    profile.json                   # committed shared contract + version pin
    policies/                      # committed workspace-specific policy
    skills/                        # committed canonical project skills
    agents/                        # committed canonical specialist definitions (a managed path today)
    workspace-assessment.json      # durable approved assessment, as appropriate
  docs/architecture/
  Product.A/                       # independent repository; local authority
  Product.B/
  .graymoon/
    engineering/                   # ignored local materialization receipts/state
      local.json                   # optional proposed local binding file
  .claude/                         # only necessary native files; generated paths ignored
  .cursor/                         # only necessary native files; generated paths ignored
  .codex/                          # local Codex agent/config projections where needed
  .agents/skills/                  # canonical or ignored skill projections, not both
```

The plugin cache/install location is owned by each harness, not the workspace. Exact paths and discovery rules are not a design commitment yet. Prefer native discovery of a single canonical skill if all selected clients demonstrably support it. Otherwise project approved canonical content into ignored native paths. Do not assume any client scans arbitrary `.engineering/` paths. Do not blanket-ignore `.claude/`, `.cursor/`, `.codex/` or `.agents/` if existing team-owned configuration lives there. Track narrowly scoped ignore rules for generated paths, preserve legacy user/team files, and verify that generated files never become tracked. Do not use symlinks or mandatory parent-relative paths for standalone repository operation.

`.graymoon/` is ignored as a whole by the `.graymoon/.gitignore` that GrayMoon writes, and every Feature root has its own `.graymoon/`. The foundation already uses `.graymoon/work-items/<slug>/`, `.graymoon/<workflow id>/` and `.graymoon/engineering-created.txt` there, so `.graymoon/engineering/` must never be a workflow id. A binding that is kept in the workspace root is not in a Feature: either each Feature gets its own materialization, or the binding lives outside the workspace per machine and user. That choice is open (section 10).

## 5. Native plugin packaging and provider compatibility

Keep GrayMoon.Engineering as the authoritative source repository. Build native plugin distributions for all three harnesses from the same release, with appropriate provider manifests and marketplace/install metadata. Evaluate the portable Agent Plugins manifest format (root `plugin.json`) for shared packaging where supported; use provider-specific overlays or generated packages where necessary, not three separately authored foundations. Consider publishing via the existing GrayMoon.Skills distribution ecosystem only after reviewing its ownership and versioning; do not create a second source of truth or require Node/npm merely to distribute Markdown and JSON.

Claude Code supports plugin skills, subagents and install scopes; Cursor supports plugins containing skills, subagents, rules, hooks and MCP integrations. Codex supports plugin-distributed skills and MCP integrations, and local custom subagents with role-specific settings. Do not assume Codex automatically discovers Claude-style agents bundled inside a plugin. Native support is not a promise of identical semantics. Verify real supported client versions and account modes before choosing exact manifests, installation channel, namespacing or automatic activation.

- Claude: investigate user/local scope versus shared project scope, namespaced skill entrypoints, plugin/project subagent precedence, skill preloads, model overrides, MCP tool naming and permission boundaries. From the documentation (read 2026-12-24, not tested): project scope writes `enabledPlugins` into the tracked `.claude/settings.json`, user and local scope do not; plugin skills are invoked as `/<plugin>:<skill>`, so `/gm-develop` and the other documented entrypoints get a prefix; a subagent that comes from a plugin ignores its `hooks`, `mcpServers` and `permissionMode` fields.
- Cursor: investigate supported individual/team marketplace or private distribution, local installation/testing, rule and skill discovery, subagent model selection, readonly semantics and restart/reload behaviour. The marketplace page announces team marketplaces as coming and does not describe private distribution.
- Codex: target local CLI and desktop first, and verify IDE extension support separately. Use documented local or Git marketplace distribution, with ref-pinned sources where supported. Validate plugin activation, skill discovery in `.agents/skills/`, explicit `$skill-name` skill invocation, duplicate-name handling, and the canonical `AGENTS.md` instruction hierarchy across independent Git roots. Use local custom-agent TOML projections for specialist roles where needed; verify `.codex/agents/` and user-level agent discovery, `model`, `model_reasoning_effort`, sandbox settings and MCP mappings against the installed client. Keep `~/.codex/config.toml` and machine-specific project `.codex/config.toml` settings outside shared Git history. Respect project trust, native sandbox/approval policies and organization-enforced requirements. Never switch to unrestricted sandboxing to make a workflow pass. Do not promise plugin-bundled native agents or identical tool restrictions without runtime proof. The plugin pages list skills, MCP servers, assets and hooks and no subagents. Skill discovery is described as going from the working directory up to the repository root: test whether a session inside a managed repository, which is its own Git root, sees the skills of the workspace root.
- Provide stable logical workflow and role IDs in the shared profile; map to actual invocations per provider. Document differences such as namespaced slash commands rather than promising identical command spelling.
- Resolve specialists and base-role overrides explicitly. Avoid relying on same-name shadowing or assuming plugin agent files can be mutated safely. Prefer supported runtime binding; if unavailable, generate distinctly named local agents from canonical definitions and route workflows to the resolved native identity.
- Plugin cache is immutable from the workspace's perspective. No per-workspace editing of installed package contents.
- Keep existing MCP registrations and optional CodeGraph support; no duplicate server instances or automatic credential provisioning. Test missing/renamed servers and unavailable permissions.

Official starting references (all twelve loaded on 2026-12-24 and cover what their label says, except as noted; reconfirm all provider references at implementation):
- [Claude Code plugin installation and scopes](https://code.claude.com/docs/en/plugins/install)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Code settings precedence](https://code.claude.com/docs/en/settings)
- [Cursor plugin introduction](https://cursor.com/changelog/2-5)
- [Cursor plugins and marketplace overview](https://cursor.com/blog/marketplace) (an overview, no distribution mechanics)
- [Cursor MCP configuration](https://cursor.com/guides/coding-agent-mcp)
- [OpenAI plugin packaging and marketplaces](https://developers.openai.com/plugins/build/plugins)
- [OpenAI plugin architecture](https://developers.openai.com/plugins/concepts/plugins)
- [Codex skills and discovery](https://learn.chatgpt.com/docs/build-skills)
- [Codex custom subagents and model settings](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [Codex configuration and trust](https://learn.chatgpt.com/docs/config-file/config-basic)

## 6. Lifecycle and user experience

### New workspace bootstrap

1. Install the engineering plugin for the current harness through its supported mechanism. Make GrayMoon MCP available; CodeGraph remains optional.
2. Open the workspace root containing `graymoon.json`, invoke the logical `gm-bootstrap` workflow (new: today bootstrap is BOOTSTRAP.md and a pasted prompt; provider-native name to be verified). As today, the writing happens in a GrayMoon Feature, so that the result is one reviewable change.
3. Perform the existing read-only discovery and comprehensive assessment: all managed repositories, instructions, architecture, frameworks, dependencies, CI, tests, documentation, AI readiness, Git policies, autonomy and gaps. Exclude reference repositories from mutation. Preserve project boundaries and independent Git histories.
4. Select relevant generic capability IDs, propose genuinely project-specific skills and specialist definitions, role requirements and shared policy. Show changes, conflicts, omissions, exact scope and hashes. Do not automatically migrate instructions or change product source.
5. After explicit approval, write only canonical workspace-owned files and necessary local bindings. Review tracked versus ignored paths. Configure the current harness using observed model and tool availability; require separate approval for model bindings/permission changes where appropriate.
6. Validate native discovery and actual execution; present any blocked workflow or unverified model/role. Commit shared files only under existing authorized GrayMoon workflow. No temporary foundation checkout required in the target architecture.

### Same workspace, another machine / harness

Clone or restore the workspace normally with GrayMoon; install the compatible engineering plugin for that machine. Resolve the pinned profile, check capabilities, models, MCP and permissions, and materialize only local configuration. A new Feature on the same machine is the same case in small: its worktree has the committed files and none of the ignored ones. No full reassessment or new commit simply because the harness changed. Reassessment remains explicit when workspace assumptions are stale. If Claude, Cursor and Codex are installed on one machine, configure each independently and retain each binding. Switching among them must not modify shared workspace files.

### Model resolution

Shared profile describes role capability/tier, approved minimum and fallback policy, not account-specific availability. Local resolver discovers actual models for the selected harness/account, proposes a mapping and records the approved result locally. Never guess model IDs or silently downgrade below an approved minimum. Record expected and observed model where the harness exposes it; mark unobservable/unchecked as such. An unavailable required role blocks affected unattended workflows; approved alternatives must remain explicit. Keep the existing gm-models concept (skill gm-model-selection, entrypoint `/gm-models`) as local reconfiguration, not a shared Git change. This replaces the committed `models` and `modelCheck` of profile version 3 and the model comparison in step 5 of REFRESH.md; the tier order in `base/models.json` and `modelExclusions` stay shared. For Codex, resolve both the model and supported reasoning effort for each role; do not equate a model name with a particular reasoning tier. Include native delegation, concurrency and depth limits in the local capability report.

### Updates, reproducibility and rollback

Pin a compatible foundation release (and immutable revision/digest where supported) and schema/contract in the shared profile. Never assume marketplace auto-update honours exact pins: resolve the actual package and validate it at activation, fail closed for incompatible/mismatched versions, and provide a supported rollback/install path before claiming reproducibility. No silent migration of shared policies or active feature profiles.

Regenerating the local projections for a compatible release is local materialization. It is not the refresh of REFRESH.md (`/gm-refresh`), which updates the workspace's own knowledge in a Feature and is published and merged like other work; keep the two names apart. A proposed shared foundation upgrade uses a GrayMoon Feature, reviews release differences and schema/profile migration, preserves workspace specialists, and obtains approval before changing committed metadata. Preserve active feature pins; do not switch an in-flight feature under its feet. Updates and uninstall must not delete workspace-authored files. Use content-hash receipts, ownership checks, interruption recovery and explicit handling of modified files.

## 7. GrayMoon MCP boundary and implementation direction

GrayMoon remains the operational authority for workspace discovery, Git/worktree/feature operations, CI, dependency ordering, integration and authorization where supported. The plugin supplies engineering reasoning and workflow instructions; it does not become another Git orchestrator. Missing mutation or authorization capabilities must block the operation rather than invite shell bypass.

Assess whether deterministic profile validation, native materialization, integrity checks, version resolution and local setup diagnostics belong in GrayMoon Desktop/engine or MCP, with a small provider adapter where genuinely necessary. Reuse existing GrayMoon functionality rather than shipping duplicate standalone Python/Node tools to every developer. Keep the plugin usable as guidance in degraded/read-only mode without MCP; label unavailable operations. Do not introduce a new runtime language dependency merely for packaging. Keep the current rule that a workspace needs nothing more than Git and the client for what the foundation delivers. The foundation build and validation (`dotnet run scripts/build.cs`, with `scripts/negative-cases.json` and `scripts/examples/`) stays maintainer-side. `tools/engineering.py` and `tests/` are the earlier implementation, reference only: do not extend or package them.

Enforce real permissions and scoped work authorization at runtime. Agent prompts, preloaded skills and readonly frontmatter are not security boundaries on their own. Preserve CI, branch protections, configured authorship, separate destructive cleanup authorization and no unsolicited commit/push/merge.

## 8. Implementation TODOs (proposed sequencing)

These items are for the full plugin and wait for section 0. The Codex tree and the installer-only plugin are the first two steps of its recommended order.

- [ ] Audit current profile schema, skill ownership, provider rendering, the BOOTSTRAP/UPDATE/REPLACE/REFRESH procedures and their shell helpers, the manifest and the acceptance scenarios (docs/acceptance.md) against the new ownership model.
- [ ] Build a small proof of concept in all three harnesses: plugin skill, workflow, subagent, canonical project extension, per-role local model binding, read-only MCP mapping and isolated worktree. Confirm real runtime discovery and permission semantics.
- [ ] Decide installation and release channels (including private use, public distribution, version pinning, rollback and possible GrayMoon.Skills relationship). No decision to publish the repository or private project material is implied.
- [ ] Design shared profile/schema migration and local binding schema, portable role/capability IDs, provenance, ownership, version compatibility and conflict handling. The profile is at profileVersion 3: a new version needs its step in UPDATE.md, as 2 to 3 has, and says where `models`, `modelCheck`, `agentOverrides` and `providers` go.
- [ ] Update the canonical build (`scripts/build.cs`) to emit all required provider packages, manifests, release integrity metadata and validation fixtures; retain one source for reusable engineering content and review upstream licenses. Add `codex` to `providers` in foundation.json. Each new consistency rule comes with a negative case and each schema change with its example, as AGENTS.md requires.
- [ ] Implement native bootstrap and local configure/doctor workflows; make discovery/assessment reusable, generate only workspace-specific content, and retain approval gates.
- [ ] Implement deterministic provider binding/materialization with narrowly scoped ignored paths, collision detection, no overwrite of unowned files, idempotent repetition and recovery, in the workspace root and in every new Feature.
- [ ] Implement model and tool resolution per harness/account, native role mapping, explicit fallback/blocking behaviour and actual execution verification.
- [ ] Rework update/refresh/replace flows for plugin lifecycle, shared schema upgrades and active-worktree version isolation.
- [ ] Plan approved migration from the current copied distribution: classify files by ownership; preserve specialists, local overrides, project records and modified managed files; remove only verified redundant copies after native functionality is confirmed. Keep rollback path and legacy provisioning until migration acceptance.
- [ ] Test all three harnesses end to end, document installation and cross-machine usage, and review security, token footprint, Git cleanliness and operational compatibility before release.

## 9. Acceptance criteria

- A fresh Claude machine bootstraps an approved workspace; fresh Cursor and Codex machines restore the same committed revision and activate equivalent workflows without a full bootstrap or tracked changes. Repeat with each of the three harnesses as the bootstrap origin; test every cross-harness transition and simultaneous installation on one machine.
- The shared profile, canonical skills, specialists, policies and architecture are sufficient for all three harnesses. Runtime model IDs, credentials, machine paths, native settings and generated files do not appear in Git status as new tracked changes or in the proposed commit.
- All three harnesses execute the same logical develop, review, verify, deliver, batch and resume scenarios with equivalent required gates, evidence and failure handling. Provider-specific limitations are explicit and unsupported automation is blocked.
- The intended specialist is actually dispatched, with the intended model where observable; read-only roles cannot mutate; missing MCP or CodeGraph, model unavailability, permission denial and plugin mismatch are handled safely.
- Independent repository and feature worktree scopes are preserved, including nested instructions, simultaneous work, standalone use, and no dependence on symlinks/submodules.
- Shared policy conflicts are reported, not silently resolved by local precedence. Existing native user files are not overwritten. Repeated local activation is idempotent; interruption, updates and uninstall preserve owned content.
- Compatible local plugin maintenance does not cause repository churn. Incompatible releases do not silently change approved behaviour. Shared upgrades and legacy cleanup are reviewed and reversible.
- No private workspace analysis, credentials or specialized proprietary knowledge leaks into the generic plugin/release. Compare loaded context size and repeated files with current copy-based delivery. Maintain or improve engineering quality, not merely file-count reduction.

### Codex-specific acceptance and portability

- [ ] Prove the same canonical project skill can be invoked through Codex without a tracked copy of generic foundation files. Measure skill list budget, verify mandatory workflow routing and avoid duplicate names or unintended implicit activation.
- [ ] Verify that each required engineering role actually resolves to the intended custom subagent, approved model and reasoning effort, with the correct scope and handoff evidence. Test unsupported model/effort, role dispatch failure and concurrency limits.
- [ ] Validate trusted and untrusted project behavior, sandbox restrictions (including protected configuration paths), read-only reviewer isolation, and separate GrayMoon work authorization for mutations. Do not bypass either Codex or GrayMoon approvals.
- [ ] Test local Codex CLI and desktop separately; include IDE extension in the support matrix if verified. Hosted/cloud execution is a separate deployment mode: require an explicit compatible workspace/MCP environment and authorization design before enabling it; local MCP access must not be assumed.
- [ ] Verify marketplace install, version pin/rollback, reload behavior and canonical instruction discovery from a GrayMoon workspace root, feature worktree and standalone managed repository. Preserve local Codex configuration and secrets on update/uninstall.

## 10. Open decisions for maintainer review

1. Exact supported installation channels for Claude, Cursor and Codex, and whether GrayMoon Desktop should offer an install/configure UI or leave installation to the native clients.
2. Whether the shared profile uses exact release pins or explicitly approved compatible ranges; how to obtain and verify an older release in each harness.
3. Exact committed canonical skill/agent paths and local projection paths, based on real discovery tests, not assumptions.
4. Where deterministic setup/validation lives (existing GrayMoon engine/MCP versus minimal adapter); no additional runtime dependency by default.
5. Whether existing GrayMoon.Skills hosts/distributes the plugin or GrayMoon.Engineering owns separate native packages.
6. How standalone repository work resolves mandatory shared policy safely and how older copied installations coexist during migration.
7. Whether the chosen models stop being committed. Today they are shared on purpose (docs/profile.md); local resolution means two people can run the same role on different models, and `modelCheck` no longer records it for the team.
8. Who materializes the ignored projections in a new Feature worktree and when (GrayMoon at Feature creation, the client at session start, or a manual step), or whether the binding lives outside the workspace so that no Feature needs it.
9. Whether Claude installs at project scope, which commits `enabledPlugins` in `.claude/settings.json` and so pins the plugin for the team, or at user/local scope, which keeps Git clean and leaves the pin to the profile alone.
10. Whether the entrypoints keep their names. A plugin skill in Claude is `/<plugin>:<skill>`; README.md, the workflows and existing habits say `/gm-develop`.
11. What replaces the manifest proof in the workspace (REFRESH.md step 6, UPDATE.md) when the managed files are in the package and not in the workspace.
12. Whether to follow section 0: Codex as a rendered tree first, the installer-only plugin as a proof of concept, and the full plugin only when a Feature can keep its own version of the instructions.

This document records the proposed direction only. Claude, Cursor and Codex plugin, skills, subagent and configuration capabilities were read in the official documentation on 2026-12-24, some Codex pages only as a summary; no actual Claude, Cursor or Codex installation, cross-machine execution, permissions or model resolution has been tested. Do not interpret this TODO as implementation authorization. No changes to foundation behaviour, source, schemas, packaging, permissions or distribution are requested by this document's creation.
