# Workspace acceptance

## Deterministic fixture checks

Run `python tools/engineering.py validate-foundation` and `python -m unittest discover -s tests -v`. CI runs both Windows and Linux. Checks cover capability uniqueness, workflow/role references, conditional references, generated custom skills, path conflict safety, idempotence, installed CLI independence, managed updates, task DAG, approval and scope evidence, assumption parking/rework, context projection staleness, checkpoint dirty changes, event status, batch dependencies and partial integration.

## Real workspace acceptance (required before unattended delivery)

- Bootstrap a representative GrayMoon workspace whose root is a Git repository with independent nested repositories and no .gitmodules. Include a linked feature worktree and a renamed reference checkout; verify no gitlinks, .gitmodules or submodule commands are introduced.
- Bootstrap a representative multi-repository workspace with reference-only foundation. Confirm repository and graph coverage, exact feature root, actual evaluated framework/AOT targets, evidence-backed domains, no unauthorized source changes. Repeat with incomplete/no CodeGraph.
- Bootstrap a legacy fixture with repeated AGENTS/CLAUDE/GEMINI bodies, contradictory same-heading rules, nested Cursor/client rules and existing overlapping skills. Audit every owner including reference/unavailable scopes; review per-file migration, reject stale/incomplete dispositions, ensure original files survive provisioning, and test standalone repo/client instruction discovery and active feature baseline compatibility.
- Audit existing prompts/specs and docs, propose classifications and owners, review and approve exact digest. Provision; confirm existing local instructions preserved. Remove the foundation and restart Claude and Cursor. Validate installed hashes and actual agent/skill/entrypoint discovery, read-only tool restrictions, model mapping and correct MCP/CodeGraph context.
- Run independent features with overlapping contracts; verify task ownership, affected-symbol analysis, reapproval after semantic drift. Test .NET 10 project with .NET 11 suggestions excluded; AOT native publish only when applicable.
- Run an approved batch with a high-risk assumption and independent feature. Confirm dependent tasks park, independent approved tasks continue, checkpoints survive process restart and no uncertain mutation is repeated. Verify event stream reflects real client operations; no automated ETA claim.
- Change scope after approval; require reapproval and revised evidence. Exercise independent test, specification, technical and documentation review. Reconcile outdated documents into owning repositories with evidence and preserve retention.
- Fail one repository integration and recover from receipts without marking delivered. Finish all required integration and document closure. Separate authorization for destructive cleanup and tracker writes.
- Upgrade from a previous installed foundation; verify unchanged-managed updates, local-conflict refusal and review exact removals. Validate actual native configuration and permissions again.

Capture client/runtime/model versions, commit IDs, test/build/CI receipts, tool schemas and evidence, token/elapsed metrics and failures. Passing fixture tests is not proof of autonomous real-client delivery.

## Assessment and autonomy acceptance

- Review all ten domains, including conflicting legacy Git rules, actual CI/build cost and missing MCP operations; distinguish findings from hypotheses and limited evidence. Confirm remediation is not applied during provisioning.
- Verify interactive default and supervised ceiling; test unauthorized operation, stale scope/profile, reference repo, wrong feature root, expired/revoked grant and missing migration evidence. Approve one bounded autonomous-delivery feature, then independently verify actual runtime restrictions and revision-bound integration after changed commits; no repeated human consent within unchanged scope. Ensure required checks, protections and separate destructive cleanup remain. Test partial recovery without replay.
