---
name: gm-clean-delivery
description: "Independently verify pre-integration gates and post-integration closure."
user-invocable: false
---

# Independently verify pre-integration gates and post-integration closure.

**Owns:** readiness/closure decision. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Verify exact approved scope and source revision evidence for tests/build/CI, independent reviews, applicable native publish, architecture, decisions, document dispositions and current upstream. Require evidence for each mandatory gate and justification for permissible non-applicability. Read work-item.json against docs/work-items.md in .engineering: compare evidence/scope-hashes.txt with scope and confirm from the scope-hashes gate that someone who did not implement wrote it (missing or older evidence is blocked: ask the lead to have the test engineer write it again), compare the revisions in every gate with gm_workspace_status, which shows the first 12 characters, compare CI with gm_ci, check that in each independent gate by differs from implementedBy, and check that no assumption with high risk has the status resolved. For a workflow without a work item (refresh) compare changes.patch and changed-files.txt in .graymoon/<workflow id>/ at the root of the Feature with the approved proposal.md there (open them by path: Git ignores the folder and a search may skip it): every change is an approved one, every approved one is there, and the revisions are the current ones. Missing or older evidence is blocked: ask the lead to have the test engineer write it again; a missing proposal.md is blocked too. Check changed workspace-owned JSON against its schema by reading, and say in the report that no validator ran. Before merge, verify no unresolved decisions or drift. After the merge, verify the result with gm_operation and gm_workspace_status and report delivery to the lead; write nothing into a repository. Partial integration is not delivered; tracker and destructive cleanup are separate. Do not implement, rewrite docs or execute merge yourself.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.

No scope extension or gate waiver. Readiness is a finding, not permission. The merge starts with gm_merge after your decision, and GrayMoon decides whether the run waits for a person; a work authorization, an approved specification or a chat message never covers it. GrayMoon binds the heads at the moment it plans the merge, not the heads the gates verified, so report every gate whose revision differs from the current head.
