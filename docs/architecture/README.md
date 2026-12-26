# Foundation architecture

The foundation is declarative. A temporary reference checkout provides independent workspace configuration by file copy; nothing from it runs in a workspace.

Sources are in `base/`, `docs/`, `providers/`, `schemas/`, `templates/` and `catalogue/`. `scripts/build.cs` checks them, renders `dist/` and writes `dist/manifest.json` with the Git blob hash of every delivered file. `dist/` is committed and holds exactly what a workspace receives: `.engineering/**`, `.claude/**`, `.cursor/**`. Skills exist once per provider. `base/models.json` orders the model families of each tier and says which client has a family; it names no model id, because the ids depend on the account. Agent files are rendered without a model. The workspace chooses one, records it in its profile and writes it into line 4; the shell helpers compare an agent file without that line, and `scripts/build.cs` holds the rendered files to the form the helpers expect. Every managed tree carries a `.gitattributes`, so the bytes and hashes are the same in every checkout: `* -text` in `.engineering/`, and one `-text` line per managed file in `.claude/` and `.cursor/`, where the workspace has files of its own. A wildcard would also cover its specialists, which are named `gm-<id>.md` too.

In a workspace the managed files are never edited, apart from the model line of an agent file. The procedures are BOOTSTRAP.md for a new workspace, UPDATE.md from one manifest to the next, REPLACE.md for an installation from before the manifest, and REFRESH.md for the workspace's own knowledge; a refresh works in a Feature without a work item and is published and merged like other work. The profile, the assessment, specialist agents, workspace skills and named agent overrides belong to the workspace and are not in the manifest. Workflow extensions are applied when a workflow is read.

Work-item records are files the lead writes by hand in the Feature. They are evidence and grant nothing. They end with gates-passed; publication and merge are read from GrayMoon and the remote. GrayMoon authorizes and runs Git operations, a person approves them there, and Git and GitHub hold what happened. Architecture belongs to the owning repositories; the workspace owns system relationships and governance. The native client and GrayMoon enforce permissions. CodeGraph is local to its context.

`tools/engineering.py` and `tests/` are the earlier implementation, kept for reference only until it is retired. Nothing delivered uses them.

## The Claude Code plugin

`plugins/claude/` is the same foundation as a plugin, rendered by `scripts/build.cs` from the same sources. `clients` in `foundation.json` lists the harnesses a plugin package is rendered for, today only `claude`; `providers` there lists the trees of the copied installation in `dist/`. `providers/plugin/` holds what is different: `changes.json` replaces text that is only right for copied files, and each entry must find its text exactly once, so a changed source fails the build instead of leaving a wrong text; BOOTSTRAP.md, REFRESH.md and the entrypoint gm-bootstrap are its own. Skills and agents are at the root of the plugin, and what a workspace has in `.engineering/` is in `foundation/`. Claude Code replaces `${CLAUDE_PLUGIN_ROOT}` only in skills and agents, so the other documents say `<foundation>`, and the entrypoints explain it.

- **Pin.** Claude Code knows a marketplace name once per machine, and adding it again from another source moves it for every project. So each release has its own marketplace name in `.claude-plugin/marketplace.json` (`graymoon-engineering-0-3-4`), and a workspace commits it in `.claude/settings.json` with a full commit hash. A Feature that adopts a release changes only its own checkout. Every workflow compares the version of the plugin with `foundation.version` in the profile first and stops when they differ.
- **Models.** An agent of the plugin has `model: inherit` and is never changed. The workflows pass the model of the committed profile when they start an agent.
- **Workspace agents.** Specialists and overrides stay files in `.claude/agents/`. They preload skills of the plugin by full name. The plugin variable is not replaced in them, so the prompt gives them the path.
- **Reading.** Files of a plugin are outside the workspace, so Claude Code asks before each read. The workspace allows the folder of its release with one rule. Claude Code ignores the rules of a folder that nobody has trusted.

Cursor and Codex have no plugin. A workspace that uses Cursor still needs the copied foundation, and a workspace with copied files has no described way to the plugin yet. TODO.md lists what is open.

## Independent repository topology

The workspace root is its own Git repository. Each declared managed repository is an independent checkout or linked Git worktree. GrayMoon's manifest and MCP define membership, dependencies, restoration and feature contexts. No .gitmodules, gitlinks, submodule initialization or recursive submodule checkout is required by this foundation. Reference checkout membership is temporary; pinned third-party references are ordinary files.
