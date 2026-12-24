# TODO: Plugin-based GrayMoon.Engineering with portable workspace specialization

**Status:** Proposal for maintainer review — not approved for implementation  
**Date:** 2026-12-24  
**Target:** `engineering` branch  
**Scope:** Claude Code, Cursor and OpenAI Codex as first-class targets; provider-neutral foundation for future harnesses.

## 1. Objective and motivating scenario

A developer uses Claude Code on machine A, Cursor on machine B and Codex on machine C. All three open the same GrayMoon workspace at the same revision and must follow the same approved engineering process, project-specific knowledge, quality gates and delivery policy. Each uses its own account, models, native configuration and MCP connections. Changing harness or machine must not require committing configuration churn, re-running the full engineering assessment, maintaining duplicate skills or changing product source.

Keep the successful prompt-driven, self-specialising engineering design: an AI discovers the workspace, understands it, proposes improvements, and generates genuinely useful project-specific skills and specialists. Change the delivery and ownership model, not the engineering methodology. The user should install the reusable engineering plugin and invoke a bootstrap workflow instead of adding a temporary foundation checkout to every workspace.

## 2. Existing baseline and limitations

The current foundation already provides the necessary separation of canonical definitions and provider projections:

- [foundation.json](foundation.json), [base/](base/) and [catalogue/](catalogue/): version 0.3.0 preview, 26 core and 3 optional capabilities, 14 agent roles and 16 workflows; reusable instructions, policies and upstream knowledge.
- [providers/README.md](providers/README.md) and [dist/](dist/): generated Claude and Cursor skills/agents, Cursor rules and common engineering assets.
- [BOOTSTRAP.md](BOOTSTRAP.md), [UPDATE.md](UPDATE.md), [REPLACE.md](REPLACE.md) and [REFRESH.md](REFRESH.md): approved discovery, file copying, hash verification, updates and refresh.
- [docs/profile.md](docs/profile.md), [docs/instruction-ownership.md](docs/instruction-ownership.md) and [docs/git-autonomy.md](docs/git-autonomy.md): workspace profile, instruction authority and controlled autonomy.

Today bootstrap copies the full distribution into `.engineering/`, `.claude/` and `.cursor/`, and checks that the delivered files are not Git-ignored. It then writes workspace-owned specialists and sets actual provider model lines in native agent definitions. The full foundation can be removed after provisioning, but reusable assets are replicated across workspaces. Per-machine model choices and provider-specific overrides are coupled to the installed workspace files. Plugin distribution should remove this coupling without losing reproducibility or integrity.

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
- Bootstrap, update/compatibility check, local configure, status/doctor, refresh and migration entrypoints.
- Provider adapters generated from a single canonical source; do not hand-maintain three independent copies of the engineering methodology.
- On-demand skill/reference loading. Do not inject the complete catalogue or all workflows into every conversation.
- Preserve the distinction between generic capability and manually invoked workflow, and keep third-party notices/provenance with redistributed material.

### 3.2 Workspace-owned assets (committed)

- Required foundation version/revision, schema and compatible MCP contract; selected capability IDs and portable workflow requirements.
- Approved workspace-wide policies, engineering constitution additions, quality gates, architecture and dependency boundaries, build/test/CI requirements and documentation ownership.
- Canonical project-specific skills (Agent Skills format where suitable) and specialist agent definitions: purpose, skills, scope, role-based model requirements and logical tool capabilities.
- Approved work-item specifications, plans, decisions, evidence and other durable records as appropriate to existing ownership policies.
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
    agents/                        # committed canonical specialist definitions
    workspace-assessment.json       # durable approved assessment, as appropriate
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

## 5. Native plugin packaging and provider compatibility

Keep GrayMoon.Engineering as the authoritative source repository. Build native plugin distributions for all three harnesses from the same release, with appropriate provider manifests and marketplace/install metadata. Evaluate the portable Agent Plugins manifest format (root `plugin.json`) for shared packaging where supported; use provider-specific overlays or generated packages where necessary, not three separately authored foundations. Consider publishing via the existing GrayMoon.Skills distribution ecosystem only after reviewing its ownership and versioning; do not create a second source of truth or require Node/npm merely to distribute Markdown and JSON.

Claude Code supports plugin skills, subagents and install scopes; Cursor supports plugins containing skills, subagents, rules, hooks and MCP integrations. Codex supports plugin-distributed skills and MCP integrations, and local custom subagents with role-specific settings. Do not assume Codex automatically discovers Claude-style agents bundled inside a plugin. Native support is not a promise of identical semantics. Verify real supported client versions and account modes before choosing exact manifests, installation channel, namespacing or automatic activation.

- Claude: investigate user/local scope versus shared project scope, namespaced skill entrypoints, plugin/project subagent precedence, skill preloads, model overrides, MCP tool naming and permission boundaries.
- Cursor: investigate supported individual/team marketplace or private distribution, local installation/testing, rule and skill discovery, subagent model selection, readonly semantics and restart/reload behaviour.
- Codex: target local CLI and desktop first, and verify IDE extension support separately. Use documented local or Git marketplace distribution, with ref-pinned sources where supported. Validate plugin activation, skill discovery in `.agents/skills/`, explicit `# TODO: Plugin-based GrayMoon.Engineering with portable workspace specialization

**Status:** Proposal for maintainer review — not approved for implementation  
**Date:** 2026-12-24  
**Target:** `engineering` branch  
**Scope:** Claude Code, Cursor and OpenAI Codex as first-class targets; provider-neutral foundation for future harnesses.

## 1. Objective and motivating scenario

A developer uses Claude Code on machine A, Cursor on machine B and Codex on machine C. All three open the same GrayMoon workspace at the same revision and must follow the same approved engineering process, project-specific knowledge, quality gates and delivery policy. Each uses its own account, models, native configuration and MCP connections. Changing harness or machine must not require committing configuration churn, re-running the full engineering assessment, maintaining duplicate skills or changing product source.

Keep the successful prompt-driven, self-specialising engineering design: an AI discovers the workspace, understands it, proposes improvements, and generates genuinely useful project-specific skills and specialists. Change the delivery and ownership model, not the engineering methodology. The user should install the reusable engineering plugin and invoke a bootstrap workflow instead of adding a temporary foundation checkout to every workspace.

## 2. Existing baseline and limitations

The current foundation already provides the necessary separation of canonical definitions and provider projections:

- [foundation.json](foundation.json), [base/](base/) and [catalogue/](catalogue/): version 0.3.0 preview, 26 core and 3 optional capabilities, 14 agent roles and 16 workflows; reusable instructions, policies and upstream knowledge.
- [providers/README.md](providers/README.md) and [dist/](dist/): generated Claude and Cursor skills/agents, Cursor rules and common engineering assets.
- [BOOTSTRAP.md](BOOTSTRAP.md), [UPDATE.md](UPDATE.md), [REPLACE.md](REPLACE.md) and [REFRESH.md](REFRESH.md): approved discovery, file copying, hash verification, updates and refresh.
- [docs/profile.md](docs/profile.md), [docs/instruction-ownership.md](docs/instruction-ownership.md) and [docs/git-autonomy.md](docs/git-autonomy.md): workspace profile, instruction authority and controlled autonomy.

Today bootstrap copies the full distribution into `.engineering/`, `.claude/` and `.cursor/`, and checks that the delivered files are not Git-ignored. It then writes workspace-owned specialists and sets actual provider model lines in native agent definitions. The full foundation can be removed after provisioning, but reusable assets are replicated across workspaces. Per-machine model choices and provider-specific overrides are coupled to the installed workspace files. Plugin distribution should remove this coupling without losing reproducibility or integrity.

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
- Bootstrap, update/compatibility check, local configure, status/doctor, refresh and migration entrypoints.
- Provider adapters generated from a single canonical source; do not hand-maintain three independent copies of the engineering methodology.
- On-demand skill/reference loading. Do not inject the complete catalogue or all workflows into every conversation.
- Preserve the distinction between generic capability and manually invoked workflow, and keep third-party notices/provenance with redistributed material.

### 3.2 Workspace-owned assets (committed)

- Required foundation version/revision, schema and compatible MCP contract; selected capability IDs and portable workflow requirements.
- Approved workspace-wide policies, engineering constitution additions, quality gates, architecture and dependency boundaries, build/test/CI requirements and documentation ownership.
- Canonical project-specific skills (Agent Skills format where suitable) and specialist agent definitions: purpose, skills, scope, role-based model requirements and logical tool capabilities.
- Approved work-item specifications, plans, decisions, evidence and other durable records as appropriate to existing ownership policies.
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
    agents/                        # committed canonical specialist definitions
    workspace-assessment.json       # durable approved assessment, as appropriate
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

## 5. Native plugin packaging and provider compatibility

Keep GrayMoon.Engineering as the authoritative source repository. Build native plugin distributions for all three harnesses from the same release, with appropriate provider manifests and marketplace/install metadata. Evaluate the portable Agent Plugins manifest format (root `plugin.json`) for shared packaging where supported; use provider-specific overlays or generated packages where necessary, not three separately authored foundations. Consider publishing via the existing GrayMoon.Skills distribution ecosystem only after reviewing its ownership and versioning; do not create a second source of truth or require Node/npm merely to distribute Markdown and JSON.

Claude Code supports plugin skills, subagents and install scopes; Cursor supports plugins containing skills, subagents, rules, hooks and MCP integrations. Codex supports plugin-distributed skills and MCP integrations, and local custom subagents with role-specific settings. Do not assume Codex automatically discovers Claude-style agents bundled inside a plugin. Native support is not a promise of identical semantics. Verify real supported client versions and account modes before choosing exact manifests, installation channel, namespacing or automatic activation.

- Claude: investigate user/local scope versus shared project scope, namespaced skill entrypoints, plugin/project subagent precedence, skill preloads, model overrides, MCP tool naming and permission boundaries.
- Cursor: investigate supported individual/team marketplace or private distribution, local installation/testing, rule and skill discovery, subagent model selection, readonly semantics and restart/reload behaviour.
 skill invocation, duplicate-name handling, and the canonical `AGENTS.md` instruction hierarchy across independent Git roots. Use local custom-agent TOML projections for specialist roles where needed; verify `.codex/agents/` and user-level agent discovery, `model`, `model_reasoning_effort`, sandbox settings and MCP mappings against the installed client. Keep `~/.codex/config.toml` and machine-specific project `.codex/config.toml` settings outside shared Git history. Respect project trust, native sandbox/approval policies and organization-enforced requirements. Never switch to unrestricted sandboxing to make a workflow pass. Do not promise plugin-bundled native agents or identical tool restrictions without runtime proof.
- Provide stable logical workflow and role IDs in the shared profile; map to actual invocations per provider. Document differences such as namespaced slash commands rather than promising identical command spelling.
- Resolve specialists and base-role overrides explicitly. Avoid relying on same-name shadowing or assuming plugin agent files can be mutated safely. Prefer supported runtime binding; if unavailable, generate distinctly named local agents from canonical definitions and route workflows to the resolved native identity.
- Plugin cache is immutable from the workspace's perspective. No per-workspace editing of installed package contents.
- Keep existing MCP registrations and optional CodeGraph support; no duplicate server instances or automatic credential provisioning. Test missing/renamed servers and unavailable permissions.

Official starting references (Codex documentation checked 2026-12-24; reconfirm all provider references at implementation):
- [Claude Code plugin installation and scopes](https://code.claude.com/docs/en/plugins/install)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Code settings precedence](https://code.claude.com/docs/en/settings)
- [Cursor plugin introduction](https://cursor.com/changelog/2-5)
- [Cursor plugin distribution](https://cursor.com/blog/marketplace)
- [Cursor MCP configuration](https://cursor.com/guides/coding-agent-mcp)
- [OpenAI plugin packaging and marketplaces](https://developers.openai.com/plugins/build/plugins)
- [OpenAI plugin architecture](https://developers.openai.com/plugins/concepts/plugins)
- [Codex skills and discovery](https://learn.chatgpt.com/docs/build-skills)
- [Codex custom subagents and model settings](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [Codex configuration and trust](https://learn.chatgpt.com/docs/config-file/config-basic)

## 6. Lifecycle and user experience

### New workspace bootstrap

1. Install the engineering plugin for the current harness through its supported mechanism. Make GrayMoon MCP available; CodeGraph remains optional.
2. Open the workspace root containing `graymoon.json`, invoke the logical `gm-bootstrap` workflow (provider-native name to be verified).
3. Perform the existing read-only discovery and comprehensive assessment: all managed repositories, instructions, architecture, frameworks, dependencies, CI, tests, documentation, AI readiness, Git policies, autonomy and gaps. Exclude reference repositories from mutation. Preserve project boundaries and independent Git histories.
4. Select relevant generic capability IDs, propose genuinely project-specific skills and specialist definitions, role requirements and shared policy. Show changes, conflicts, omissions, exact scope and hashes. Do not automatically migrate instructions or change product source.
5. After explicit approval, write only canonical workspace-owned files and necessary local bindings. Review tracked versus ignored paths. Configure the current harness using observed model and tool availability; require separate approval for model bindings/permission changes where appropriate.
6. Validate native discovery and actual execution; present any blocked workflow or unverified model/role. Commit shared files only under existing authorized GrayMoon workflow. No temporary foundation checkout required in the target architecture.

### Same workspace, another machine / harness

Clone or restore the workspace normally with GrayMoon; install the compatible engineering plugin for that machine. Resolve the pinned profile, check capabilities, models, MCP and permissions, and materialize only local configuration. No full reassessment or new commit simply because the harness changed. Reassessment remains explicit when workspace assumptions are stale. If Claude, Cursor and Codex are installed on one machine, configure each independently and retain each binding. Switching among them must not modify shared workspace files.

### Model resolution

Shared profile describes role capability/tier, approved minimum and fallback policy, not account-specific availability. Local resolver discovers actual models for the selected harness/account, proposes a mapping and records the approved result locally. Never guess model IDs or silently downgrade below an approved minimum. Record expected and observed model where the harness exposes it; mark unobservable/unchecked as such. An unavailable required role blocks affected unattended workflows; approved alternatives must remain explicit. Keep the existing gm-models concept as local reconfiguration, not a shared Git change. For Codex, resolve both the model and supported reasoning effort for each role; do not equate a model name with a particular reasoning tier. Include native delegation, concurrency and depth limits in the local capability report.

### Updates, reproducibility and rollback

Pin a compatible foundation release (and immutable revision/digest where supported) and schema/contract in the shared profile. Never assume marketplace auto-update honours exact pins: resolve the actual package and validate it at activation, fail closed for incompatible/mismatched versions, and provide a supported rollback/install path before claiming reproducibility. No silent migration of shared policies or active feature profiles.

A compatible local refresh regenerates only managed local projections. A proposed shared foundation upgrade uses a GrayMoon Feature, reviews release differences and schema/profile migration, preserves workspace specialists, and obtains approval before changing committed metadata. Preserve active feature pins; do not switch an in-flight feature under its feet. Updates and uninstall must not delete workspace-authored files. Use content-hash receipts, ownership checks, interruption recovery and explicit handling of modified files.

## 7. GrayMoon MCP boundary and implementation direction

GrayMoon remains the operational authority for workspace discovery, Git/worktree/feature operations, CI, dependency ordering, integration and authorization where supported. The plugin supplies engineering reasoning and workflow instructions; it does not become another Git orchestrator. Missing mutation or authorization capabilities must block the operation rather than invite shell bypass.

Assess whether deterministic profile validation, native materialization, integrity checks, version resolution and local setup diagnostics belong in GrayMoon Desktop/engine or MCP, with a small provider adapter where genuinely necessary. Reuse existing GrayMoon functionality rather than shipping duplicate standalone Python/Node tools to every developer. Keep the plugin usable as guidance in degraded/read-only mode without MCP; label unavailable operations. Do not introduce a new runtime language dependency merely for packaging. The existing foundation build and validation tooling can remain maintainer-side until a reviewed replacement is justified.

Enforce real permissions and scoped work authorization at runtime. Agent prompts, preloaded skills and readonly frontmatter are not security boundaries on their own. Preserve CI, branch protections, configured authorship, separate destructive cleanup authorization and no unsolicited commit/push/merge.

## 8. Implementation TODOs (proposed sequencing)

- [ ] Audit current profile schema, skill ownership, provider rendering, bootstrap/update scripts, managed manifests and acceptance tests against the new ownership model.
- [ ] Build a small proof of concept in all three harnesses: plugin skill, workflow, subagent, canonical project extension, per-role local model binding, read-only MCP mapping and isolated worktree. Confirm real runtime discovery and permission semantics.
- [ ] Decide installation and release channels (including private use, public distribution, version pinning, rollback and possible GrayMoon.Skills relationship). No decision to publish the repository or private project material is implied.
- [ ] Design shared profile/schema migration and local binding schema, portable role/capability IDs, provenance, ownership, version compatibility and conflict handling.
- [ ] Update the canonical build to emit all required provider packages, manifests, release integrity metadata and validation fixtures; retain one source for reusable engineering content and review upstream licenses.
- [ ] Implement native bootstrap and local configure/doctor workflows; make discovery/assessment reusable, generate only workspace-specific content, and retain approval gates.
- [ ] Implement deterministic provider binding/materialization with narrowly scoped ignored paths, collision detection, no overwrite of unowned files, idempotent refresh and recovery.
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

This document records the proposed direction only. Codex native plugin, skills, subagent and configuration capabilities were reviewed against current official documentation; no actual Claude, Cursor or Codex installation, cross-machine execution, permissions or model resolution has been tested. Do not interpret this TODO as implementation authorization. No changes to foundation behaviour, source, schemas, packaging, permissions or distribution are requested by this document's creation.
