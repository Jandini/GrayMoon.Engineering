# Foundation development

This repo contains reusable engineering methodology only. Never store consumer-specific source, private architecture or work items here. Preserve backwards compatibility, pinned upstream references, license notices, and fixture-based tests. Do not weaken mandatory safety, independent review or clean-delivery policies. No commits or pushes outside explicitly authorized scope.

- `dist/`, `plugins/`, `.claude-plugin/` and `.grok-plugin/` are rendered. Change the sources, run `dotnet run scripts/build.cs -- --write`, and commit them together. Text that is only right for copied files gets an entry in `providers/plugin/changes.json`, and text that Grok Build needs in another form one in `changes.grok.json` beside it. `dotnet run scripts/build.cs` checks, and CI runs it.
- A new consistency rule in `scripts/build.cs` comes with a negative case in `scripts/negative-cases.json`.
- A schema change comes with a change of its filled example in `scripts/examples/`; the examples are checked, not delivered.
- Nothing in `dist/` may need more than Git in a workspace, or name a command of `tools/engineering.py`.
- `tools/engineering.py`, `tests/`, `templates/autonomy-policy.json` and the schemas marked reference only are the earlier implementation, kept until it is retired. They describe a merge grant recorded in a file, which contradicts the current rules. Do not extend them.
- ASCII hyphens only, no em or en dashes. Upstream snapshots stay byte for byte as pinned.
