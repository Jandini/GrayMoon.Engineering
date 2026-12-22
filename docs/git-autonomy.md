# Scoped Git and integration autonomy

GrayMoon.Skills and installed GrayMoon MCP own workspace operations. This foundation coordinates authorization and records evidence, never replaces runtime controls. An operating mode is a ceiling, not permission. More restrictive existing instructions remain binding until explicitly reconciled and migrated.

| Mode | Maximum ordinary workflow grant |
|---|---|
| interactive (default) | None; explicit per-operation approval |
| supervised-autonomous | sync, prepare-feature, stage, commit, push, create-pr, update-dependencies; integration separately authorized for exact revisions |
| autonomous-delivery | Same, plus merge-eligible-prs after independent review, current CI, Clean Delivery and protections |

No normal development grant permits force push, history rewrite, direct default-branch writes, protection bypass, credential/permission changes, destructive cleanup, release publishing or external tracker writes. Separate authority and actual supported operations are required; prohibited actions remain prohibited. Normal CI artifacts only within approved scope; releases and additional paid actions require separate consent. No Git submodules. Preserve configured authorship and per-repository commits.

profile.autonomyPolicy records mode, allowedOperations, rationale, migrationStatus, migrationEvidence and runtimeEvidence. Draft is interactive with empty operations. Non-interactive selection needs verified runtime capabilities and completed approved migration evidence; while pending, select interactive and preserve recommendation in workspaceAssessment.gitPolicy. Profile approval does not approve work. Adopt a new mode through reviewed update.

## Workflow authorization

After actual user approval of specification/design digest and operational scope, record approvals.workflow: feature ID, scope digest, installed profile digest, actual feature root, explicit writable repository names, operations, approvedBy, actual evidence, expiresAt with timezone and revoked=false. No wildcard grants. Confirm source/target branches, remote identity, reference flags, context ID and current authorization with GrayMoon MCP before each operation. Use installed utility check-operation --item <folder> --operation <name> --repository <repo> to check recorded scope. On unknown tools or policy conflicts stop, not raw Git fallback.

Authorize synchronization before feature preparation; initial feature creation may require one-off approval before a feature-local record exists. No product writes before approved scope. Commit only meaningful verified changes, individually per repo. Push only necessary changes, create evidence-based PRs, update dependency pins as required. Do not repeatedly trigger equivalent builds or replay successful operations. After publishing/reconciling, sync and review drift, refresh exact revision evidence. If an existing valid autonomous-delivery grant covers merge-eligible-prs for all affected repositories, bind-integration records exact verified revisions using original authorization evidence; no new human approval is inferred. Otherwise require explicit integration approval of exact revisions. Runtime still enforces CI, protections and merge eligibility. Every merge rechecks grant/expiry, context and actual target. Material scope/repository/profile change, revocation or expiry blocks reuse. Revised commits within unchanged scope need refreshed evidence and exact binding, not necessarily renewed human consent.

Partial merge remains partial; record source/merged revisions and receipts; never replay success. If grant expires, stop further mutations; obtain renewed authority. Historical closure can verify past receipts without granting new mutations. Destructive cleanup separately authorized. Batch authorization explicitly enumerates feature grants, not generic all-project approval.

## Local checks versus security

The utility validates local records, scope and expiry. It neither authenticates the human nor calls GrayMoon, determines live branch protection, grants permissions or executes Git commands. Verify actual authorization and enforcement independently. If native client cannot constrain mutation role, use restricted runtime or remain interactive.
