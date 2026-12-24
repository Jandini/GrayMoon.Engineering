# Foundation architecture

The foundation is declarative. A temporary reference checkout provides independent workspace configuration by file copy; nothing from it runs in a workspace.

Sources are in `base/`, `docs/`, `providers/`, `schemas/`, `templates/` and `catalogue/`. `scripts/build.cs` checks them, renders `dist/` and writes `dist/manifest.json` with the Git blob hash of every delivered file. `dist/` is committed and holds exactly what a workspace receives: `.engineering/**`, `.claude/**`, `.cursor/**`. Skills exist once per provider. `base/models.json` is the one table that maps the model of a base agent to a Cursor model id; the Cursor agent files are rendered from it, and it is delivered as `.engineering/models.json`. Every managed tree carries a `.gitattributes`, so the bytes and hashes are the same in every checkout: `* -text` in `.engineering/`, and one `-text` line per managed file in `.claude/` and `.cursor/`, where the workspace has files of its own. A wildcard would also cover its specialists, which are named `gm-<id>.md` too.

In a workspace the managed files are never edited. The profile, the assessment, specialist agents, workspace skills and named agent overrides belong to the workspace and are not in the manifest. Workflow extensions are applied when a workflow is read.

Work-item records are files the lead writes by hand in the Feature. They are evidence and grant nothing. They end with gates-passed; publication and merge are read from GrayMoon and the remote. GrayMoon authorizes and runs Git operations, a person approves them there, and Git and GitHub hold what happened. Architecture belongs to the owning repositories; the workspace owns system relationships and governance. The native client and GrayMoon enforce permissions. CodeGraph is local to its context.

`tools/engineering.py` and `tests/` are the earlier implementation, kept for reference only until it is retired. Nothing delivered uses them.

## Independent repository topology

The workspace root is its own Git repository. Each declared managed repository is an independent checkout or linked Git worktree. GrayMoon's manifest and MCP define membership, dependencies, restoration and feature contexts. No .gitmodules, gitlinks, submodule initialization or recursive submodule checkout is required by this foundation. Reference checkout membership is temporary; pinned third-party references are ordinary files.
