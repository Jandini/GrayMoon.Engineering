# Bootstrap a workspace with the plugin

Work from the root of the target GrayMoon workspace: the folder with graymoon.json, an independent Git repository. Do it in a GrayMoon Feature, so that the result is one reviewable change. `<foundation>` is the foundation folder of the plugin; a workflow gives its real path. Never write into it.

This procedure is for a workspace without an installation. When `.engineering/manifest.json` or a delivered `.claude/agents/gm-*.md` exists, the workspace has the copied foundation: stop and say so. Moving such a workspace to the plugin is not described yet.

Never create .gitmodules or gitlinks, and never turn repositories into submodules. During discovery change nothing: no product source, no commit, no permission change, no document removed.

## 1. Discover

1. Resolve the workspace, the context, the repositories, their revisions, reference flags and uncommitted changes with gm_workspace_status. Without GrayMoon MCP, read the files and Git only, and record mutation as blocked.
2. Read `<foundation>/constitution.md`, `<foundation>/skill-ownership.json`, `<foundation>/policies/policies.json` and `<foundation>/bootstrap/SKILL.md`.
3. Use CodeGraph for discovery when the workspace has an index: check its root, freshness and coverage, and verify findings in source. Without it, search the source and record the gap. Inspect the effective build configuration, frameworks, Native AOT targets and CI.
4. Audit documents with `<foundation>/bootstrap/documentation-audit.md`, and every client instruction file with `<foundation>/docs/instruction-ownership.md`. Consolidate nothing yet.
5. Complete the assessment: `<foundation>/bootstrap/workspace-assessment.md` and `<foundation>/bootstrap/git-policy-assessment.md`.

## 2. Propose

Copy `<foundation>/templates/profile.json` and `<foundation>/templates/workspace-assessment.json` to the ignored `.graymoon/` folder of the workspace and fill them in there, as `<foundation>/docs/profile.md` describes. `foundation.version` is `version` in `<foundation>/foundation.json`. `foundation.revision` is the commit that `extraKnownMarketplaces` in `.claude/settings.json` pins; for a tag, the commit it points to. Choose the models as gm-model-selection describes, up to its proposal.

`.claude/settings.json` must have these three entries and keep everything else it has. Installing the plugin at project scope writes the first two:

- `extraKnownMarketplaces`: the marketplace of this release, with `ref` set to a tag or a full commit hash, not a branch;
- `enabledPlugins`: the plugin of that marketplace, and of no other release;
- `permissions.allow`: `Read(~/.claude/plugins/cache/gm-engineer-0-4-0/**)`. The roles read the documents of the plugin, and without the rule each read asks and an unattended run is refused. It allows reading this release only.

Show the person: the profile and the assessment with their `git hash-object` hashes, the change of `.claude/settings.json`, the specialist agents and agent overrides you intend to write, the proposed model of each agent with the reason where it is not the first choice, coverage gaps, the proposed disposition of documents and instruction files, open decisions, and the Git policy recommendation.

Stop until the person approves. The approval covers these files and nothing else: no commit, no change to other existing files.

## 3. Write the workspace's own files

- `.engineering/profile.json` and `.engineering/workspace-assessment.json`, the approved files from `.graymoon/`. Hash both again and compare with the approved hashes; when one differs, stop. Copy only when the target does not exist.
- `.claude/settings.json`, only the approved entries.
- `.claude/agents/gm-<id>.md` for each specialist, from `<foundation>/templates/agents/specialist.claude.md`, and for each override.
- `.claude/skills/workspace-<name>/SKILL.md` where the profile lists a workspace skill.

No file of the plugin is copied into the workspace. When Git ignores one of these paths, the person decides about the rule.

## 4. Check and hand over

Review the result with the person, who reads every new file in full. Commit through GrayMoon only when the person asks for it. Each person who works in the workspace trusts the folder in Claude Code and installs the release once, because Claude Code ignores the settings of a folder that is not trusted.

Start the client in the root of the Feature. Check that `claude plugin list` shows this release as enabled there, that a workflow reads its documents without a question, and which model each role ran on, as gm-model-selection describes under Check. An agent nobody checked is not checked.

Keep unresolved decisions visible.
