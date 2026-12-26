# TODO: GrayMoon.Engineering as a plugin for every harness

**Updated:** 2026-12-26. Foundation 0.4.0, branch `engineering`.

This file says what is being built, what is decided, what was proven and what is open. It does not authorize implementation, installation, a commit or a release.

The first version of this file (2026-12-24) was a long proposal that argued against a plugin and then described one with models and bindings kept per machine. The maintainer decided otherwise, so that text was removed. It is in the history of this file at commit `b6b4096`.

## What we are doing

GrayMoon.Engineering is one engineering method: 29 skills, 14 roles, 16 workflows and the foundation documents. Today a workspace gets it in one of two ways:

- **Copied** from `dist/` into `.engineering/`, `.claude/` and `.cursor/`. This is the released form and it stays.
- **As a Claude Code plugin** from `plugins/claude/`. This is a preview, on trial in the GrayMoon workspace since 2026-12-24. The trial looks good so far.

The goal: a person installs the plugin in the harness they use, runs `/gm-bootstrap` once in a workspace, and has the same method, the same gates and the same workflows in every harness. No temporary checkout of this repository, no copy of the generic files in the workspace.

The harnesses:

| Harness | State |
|---|---|
| Claude Code | Preview package, installed and used |
| Grok Build (the CLI that replaced Cursor Agent) | Preview package without bootstrap, in `plugins/grok/`. Its parts were proven with a test plugin; not yet installed from GitHub |
| Codex | Nothing built. Facts read from its source, its documentation and the installed CLI |
| Cursor (the editor) | Nothing built, nothing verified. Whether it is a target at all is open |

What a workspace keeps for itself, in every harness: `.engineering/profile.json` and the assessment, its specialists and overrides, its own skills, `AGENTS.md`, and its MCP registrations. The plugin never holds anything of one workspace.

## Decided

| Date | Decision |
|---|---|
| 2026-12-24 | The method is delivered as a plugin, not only as copied files |
| 2026-12-24 | Models stay in the committed profile. A workflow passes the model when it starts a role |
| 2026-12-24 | The entrypoints keep their names (`/gm-develop`). The qualified name is for the case that a harness reports the short one as ambiguous |
| 2026-12-24 | This repository holds its own packages, rendered from its sources by `scripts/build.cs` |
| 2026-12-25 | Claude Code keeps working as it does now. A workspace on the 0.3.4 preview is not broken by later work |
| 2026-12-25 | The plugin is called `gm-engineer`. The package had the name `graymoon-engineering` up to 0.3.4, which the trial workspace still pins; from 0.4.0 it has the new one |
| 2026-12-25 | The harnesses can be installed side by side on one machine, and a machine without Claude Code must work |
| 2026-12-26 | A release is an official tag, made when the release is ready and tested. One release for a machine is enough: a Feature does not need its own. The pin per project of the trial (a marketplace name for each release, at a commit) is how the trial is run, not a requirement |
| 2026-12-26 | The copied installation in `dist/` is not removed or migrated by this work |

## Proven

With Claude Code 2.1.358 on Windows:

- The plugin installs from GitHub at a full commit hash, and the installed files are the ones of `plugins/claude/`. A `file://` source is refused.
- Roles of a plugin and of a workspace preload skills of the plugin, by short and by full name. A model passed at the start of a role is used.
- Reading documents of a plugin is refused in an unattended session without a read rule. One rule with `~` allows it for the session and its agents. The same rule in the settings of a folder nobody trusted is ignored.
- `/gm-status` started the lead on the model of the profile, and stopped at once when the profile named another version.
- Two project folders on one machine each had only their own release enabled when the marketplace names differ.

Read, not run (2026-12-26). The sources and the details are in the GrayMoon workspace, `docs/todo/cursor-grok-plugin-approach.md`:

- **One repository serves every harness.** Each harness reads its own index at the repository root and takes a plugin from a folder below it: `.claude-plugin/marketplace.json`, `.grok-plugin/marketplace.json`, and `.agents/plugins/marketplace.json` for Codex. No harness needs its manifest at the repository root. An earlier note here said Codex does; that was wrong.
- **Every harness can be pinned to a tag or a commit.**
- **Grok Build** takes skills and roles from a plugin. It reads a role's `tools:`, also with the Claude tool names (run on 2026-12-26). It fills in the plugin root variable in skills started as a command and in the text of a role (run). It installs for the user, not for a project.
- **Codex** takes skills from a plugin and no roles. Roles are TOML files in `.codex/agents/` or `~/.codex/agents/`, and a role cannot be made read-only in its own file. There is no plugin root variable in skill text. It also reads the Claude index, so it may offer the Claude package as its own.

## Open

Decisions for the maintainer:

- [ ] **Shape of the packages.** One folder per harness in this repository, rendered by the build (`plugins/claude/`, `plugins/grok/`, `plugins/codex/`), or one folder that all harnesses share. The facts favour one folder per harness: the role files differ in format and in tool names, and Codex has no role files in a plugin at all. Separate repositories are not needed.
- [ ] **Cursor, the editor.** Whether it gets a package, now that the work is done in Grok Build. Nothing about Cursor's plugin format was verified.
- [ ] **Where a workspace's own role files and skills live without Claude Code.** The bootstrap writes them under `.claude/` today, and the profile schema accepts an override only under `.claude/agents/` or `.cursor/agents/`.
- [ ] **A tag on commit `9fab6cf`.** The trial pins it, and it is reachable only through the branch.
- [ ] **A licence for the package**, and the version of the first release that has it.

Work, in order:

1. [ ] Proof in Grok Build and in Codex, before any package is written (done on 2026-12-26, except installing into Grok Build from GitHub): install at a tag, skills and roles found, one role started on a named model, one foundation document read, a read-only role that cannot write and still has its MCP tools.
2. [ ] Rename the package to `gm-engineer` and render the packages the decision above chose, each rule of the build with its negative case.
3. [ ] The bootstrap for each harness: what it writes, and where.
4. [ ] Adopting a newer release: a procedure for the plugin in place of UPDATE.md. The rename makes it necessary for the trial workspace.
5. [ ] Acceptance scenarios for the plugin. `docs/acceptance.md` describes copied files and is not in the package.
6. [ ] The first tagged release.

Not tested yet in Claude Code: `/gm-bootstrap` from start to end, the read rule from the settings of a trusted folder, and every workflow other than `/gm-status`.

Later, not part of this work:

- Moving a workspace with copied files to the plugin, and what happens to its overrides and specialists.
- Whether the plugin replaces the copied installation.

## Rules that stay

- One source. The packages are rendered from `base/` and never edited by hand.
- A workspace needs nothing more than Git and the harness for what the foundation delivers. No new runtime for packaging.
- GrayMoon stays the authority for Git, Features, CI and merges. The plugin supplies the method and never becomes another Git tool.
- A prompt, a preloaded skill and a read-only line in a role file are not a security boundary. A missing MCP tool or permission stops the work; it is not worked around.
- A check that was not run is recorded as not run.
