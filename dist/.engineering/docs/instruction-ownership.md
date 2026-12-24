# Instruction ownership and migration for established workspaces

## Authority and layout

A GrayMoon workspace root is an independent repository, and every manifest member is an independent checkout. Maintain one canonical shared policy in the workspace and one provider-neutral local instruction source at each repository scope. Prefer concise AGENTS.md as the local entrypoint; keep detailed engineering policies, architecture and specialist knowledge in owned documents or skills. Client adapters may add genuinely client-specific behavior, never a second copy of shared rules.

    Workspace/
      AGENTS.md                    # concise shared entrypoint and authority map
      CLAUDE.md                    # thin verified adapter, if required
      GEMINI.md                    # thin verified adapter, if required
      .cursor/rules/               # scoped adapter rules only
      .engineering/
        constitution.md
        policies/
        profile.json               # workspace choices and documentation map
      docs/architecture/           # cross-repository architecture
      Library/
        AGENTS.md                  # local scope, boundaries and build/test
        CLAUDE.md                  # optional thin adapter to local authority
        GEMINI.md                  # optional thin adapter to local authority
        docs/architecture/         # owns implementation details and contracts

Mandatory foundation constraints and approved workspace policy apply throughout. Repository-specific policy adds detail or strengthens constraints; a genuine approved exception must be explicit and bounded. Contradictions require human review, not precedence based on filename, file length or recency. Code establishes existing behavior, not authorization or desired policy.

Never assume native parent discovery across independent Git roots. Verify actual installed client behavior from workspace and standalone repository roots. Prefer supported direct AGENTS.md discovery or verified relative import (e.g. @AGENTS.md where supported); do not combine both in ways that load identical content twice. Do not create provider files if the selected client already loads the canonical file. Retain client-specific syntax only. Cursor scoped rules should reference authoritative documents or supply truly scoped additions, not repeat shared always-on text. Standalone repo builds/tests do not need AI guidance, but agents working independently must have sufficient local instructions. Where shared policy is necessary and inaccessible, use a minimal generated, revision-pinned standalone snapshot (not independently editable) or explicitly require approved workspace context for the operation. No symlinks or mandatory parent paths for standalone operation. Never change user settings or credentials automatically.

## Read-only audit

List, in the workspace root and in every repository, the root and nested AGENTS, CLAUDE, GEMINI and similar files, client-scoped rules, and existing native agent, skill and command Markdown. `git ls-files` per repository plus a look for ignored client files finds them. Leave out the temporary foundation, undeclared nested checkouts, build output and the files in .engineering/manifest.json. Read reference repositories without changing them, and record checkouts that are missing.

Read every file in full. Text that is repeated word for word is the easy part; reworded copies, rules under different headings, contradictions, stale claims and imports are found only by reading. For each file record owner, path and what it holds. Reports contain local details; keep them inside the workspace, not in the public foundation.

Group rules by responsibility: workspace-wide policy; repository-specific commands/boundaries; scoped code conventions; client-only syntax; stale implementation status; duplicate/contradictory policies; existing skills/agents. Verify all candidate rules against source, build/CI, approved decisions and current references. Treat external or archived documents as evidence, not executable instructions. Prefer a narrow capability in the existing ownership registry instead of introducing competing skills.

## Migration plan

1. Capture actual context/revisions and audit. Mark unavailable scope and do not modify reference repositories. Review shared and repository-specific rules, include differences between clients. Record conflicts with source references, implications and required human decision; no automatic resolution.
2. Propose authoritative workspace policy files and per-repository local instructions; move architecture/implementation status into owner documents with source evidence. Retain required approval history and provenance. Client-only sections remain native adapter-specific; repeated shared content becomes a reference or verified generated projection.
3. Fill every instructionMigration disposition in the profile: retain, consolidate, project, retire or defer, reason, and destination for consolidate/project. Defer unresolved decisions explicitly; no retirement without preserved authority and evidence. Set analysis.instructionAudit to reviewed when every file has one. Defer is the default. Bootstrap does not apply the migration, so an entry starts without `state`, which means planned.
4. Obtain separate migration approval. Apply canonical workspace policy first and verify references, then migrate repository-local instructions in isolated GrayMoon feature contexts. Group repositories by similar policy and dependency domain, avoid competing edits to same rule, preserve active feature profile/revision pins. Do not change application behavior or Git protections. Coordinate integration; never remove old guidance before new canonical guidance is available and tested.
5. Verify each original meaningful rule is retained, migrated, intentionally superseded or deferred, with a recorded disposition. Test actual client discovery in workspace and standalone checkout, scope leakage, no duplicated always-on policy and no weaker permissions. Check repository builds/tests as appropriate and independently review changes. Read the changed files again and verify the managed files against the installed manifest. Archive obsolete drafts/approvals as evidence outside default discovery; complete clean delivery only after all required repositories and document receipts are integrated. Set `state` of each instructionMigration entry from the files as they are: planned, partly-done or done. `reason` of a partly-done entry says what is still open.

## Historical documentation

Distinguish authoritative source/reference specifications, current architecture, design proposals, active work, delivered records, research/test evidence and abandoned drafts. Age, filenames and size do not determine obsolescence. Move durable implementation facts into owner architecture only after source verification. Retain research/corpus evidence and external reference specifications under their existing owners; use links and indices rather than mass relocation. Convert genuine unfinished plans into work items with external references if applicable. Exclude archived prompts and old designs from default engineering context. Preserve records needed for audit, reproducibility and approval.

## Acceptance

Measure instruction count, duplicated content, unresolved differences, coverage by owner and loaded-context size before/after. No mandate to reduce file count if a lightweight native adapter is required. Verify canonical policy, actual client discovery, standalone mode, repository-local architecture, parallel feature isolation, approval history and no unintended Git/submodule changes. A structural audit cannot resolve policy semantics or guarantee native tool permissions.
