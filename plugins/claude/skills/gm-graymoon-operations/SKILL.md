---
name: gm-graymoon-operations
description: "Use installed GrayMoon operational capabilities for authorized workspace Git, CI and integration operations."
user-invocable: false
---

# Use installed GrayMoon operational capabilities for authorized workspace Git, CI and integration operations.

**Owns:** operation receipts. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

This is a routing/authorization bridge, not another GrayMoon.Skills implementation. Discover current installed graymoon-workspace, graymoon-feature, graymoon-changes, graymoon-ci, graymoon-publish, graymoon-merge and graymoon-operation-recovery and actual tool schemas. Refresh before preparing a Feature. Scope each operation to actual feature/repo context; do not bypass MCP with raw Git mutations. Use the existing GrayMoon repository manifest and independent worktrees. No git submodule add/init/update, gitlinks or .gitmodules generation; do not replace GrayMoon restoration or feature management with upstream worktree/submodule instructions. Preserve protections, CI and dependencies. Record operation receipts; after partial failure use installed recovery skill rather than repeat blindly. Never force cleanup without separate authorization. When no gm_ tool can do the requested action, stop and say so. The engineering readiness decision is gm-clean-delivery.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.

## Permission to commit and push

Read ${CLAUDE_PLUGIN_ROOT}/foundation/docs/git-autonomy.md; it is the full rule. In short:

1. Probe with gm_workspace_status in the Feature. `elevatable` names what this client may ask for; `authorization` shows a request or an approval that is already open.
2. When `elevatable` names what the work needs, and only after a person approved the specification, ask once with gm_authorization, action request. Tell the person once that it is on the Agents page in GrayMoon, and let the work go on: planning, context and implementation need no commit right. Read the state with action get before the first commit. Only state approved is permission; a chat message that says "approved" is not. While the request is undecided, and after it expired undecided, only commit and push are parked. No request is needed when an approved authorization is already open.
3. With an approved work authorization, commit with gm_changes_commit and push with gm_publish in that Feature until it ends. Do not ask again for each commit. Record `authorization <id> approved at <time>` in the handoff note.
4. After an expiry read the handoff note first. The rule is: one new request for each expiry of an authorization that had been approved; never a second request for the same expiry; a request that expires undecided is never repeated by the agent. Send it only while the approved specification and scope are unchanged and the work is not finished: same Feature, same operations, and a note that it continues the same work item. Record `re-request <id> sent for the expiry of <id>`. When it is denied or expires undecided, tell the person and leave commit and push parked. Never repeat a denied or revoked one on your own.
5. Release it with action release when an assumption is answered differently, when the scope changes, and when the work is done or abandoned.
6. When `elevatable` is missing or empty, stay interactive: commit or push only on the person's explicit request for that action, still through gm_ tools.

A work authorization, an approved specification or a chat message never covers a merge. Start it with gm_merge after the readiness gate has passed for the current revisions; GrayMoon decides whether the run waits for a person on the Agents page or runs under a standing approval the person switched on there. Never decide that yourself and never ask for it in the chat. Follow the operation with gm_operation to the end; a partial merge stays partial, and what succeeded is never replayed. A work authorization never covers the main checkouts.

Never use raw git commit, git push or a gh merge, never force-push, and never work around a refusal, a protected branch or a hold. One commit per repository per task group whose tests pass, before its gates run; after the gates passed the commit of the record with gates-passed (docs/work-items.md); then one push at the publish step. gm_publish can commit dependency versions: the affected gates run again for such a commit. No empty commits and no pushes only to start CI. Recover from actual receipts.
