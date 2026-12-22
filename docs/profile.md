# Profile specialization

Use inventory/draft/validate-profile to generate and review an exact configuration. The draft is intentionally not approved. Mark analysis.status reviewed only after actual repository/architecture analysis and review; populate coverage with every repository, and document missing/unavailable evidence in gaps. Set documentationAudit reviewed or not-applicable with a reason.

Domains: id, owner (repository name or $workspace), architecture (owner-relative path), evidence (source path/revision/symbol).
Custom skills: id (workspace-*), responsibility (unique slug), domain, activation, output, instructions, evidence. Prefer existing capability + domain-specific role instructions; do not duplicate a base responsibility. Native AOT and .NET 11 are optional; choose only where actual targets require them.
Specialization: id, extends (base role), skills (selected additional capability names), model (optional Claude alias), activation, instructions, evidence, gates. Role inherits base permission intent. Cursor model mapping is explicit; confirm real provider ID.
Workflow extension: workflow, id, after (existing step), role, skill (assigned to role), reason, requiresHuman (optional). Extensions never replace mandatory gates; use a pre-integration anchor for verification. Post-delivery steps must be explicitly marked postDelivery and cannot be required gates.
readOnlyMcpTools: map base read-only role IDs to exact discovered tool names. Validate the server/tool is actually read-only with runtime restrictions. A string match is not a permission boundary.
technologySelections: optional blazor or aspnetcore with source evidence; only matching specialist reference files are delivered. Verify static suggestions against actual project configuration.
tracker: provider local/github/jira/azure-devops/other; for external tracker select gm-tracker and actual integration permissions.

instructionMigration: one disposition per discovered unmanaged instruction/capability file (owner, path, sha256, action retain/consolidate/project/retire/defer, reason; destinationOwner and destinationPath for consolidate/project). Reference files retain/defer only. analysis.instructionAudit must contain status reviewed and the matching audit digest; record unavailableDisposition for absent checkouts. Draft entries default to defer, not authorization or semantic resolution. Review actual files, conflicts, and migration order. Provision/update validates coverage and source hashes; it does not apply changes to existing instructions. Run audit-instructions locally. See docs/instruction-ownership.md.

Canonical .engineering files and native projections have lock hashes. Preserve existing instructions and external user settings; compare managed files before adopting updates. The tool validates structural ownership and overlap, not semantic quality; review new skills against positive/negative activation scenarios.

## Assessment and autonomy

workspaceAssessment: required ten-area reviewed record bound to inventoryDigest; see assessment.schema.json and docs/workspace-assessment.md. autonomyPolicy: interactive by default; non-interactive requires completed migration and runtime evidence. See docs/git-autonomy.md. A reviewed profile is not an operational grant; record individual approved feature scopes separately.
