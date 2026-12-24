# Git and integration authority

GrayMoon owns workspace operations and enforces who may run them. This foundation says when to ask and what to do with the answer. Nothing written in a file - profile, policy, workflow, work-item record - and no chat message replaces an approval GrayMoon asks for.

## Who allows what

| Operation | What allows it |
|---|---|
| Read status, changes and CI | The client's own permissions |
| Create a Feature, change local files in it | The client's own permissions, for work a person asked for |
| Commit, push, open pull requests and update dependencies in a Feature | An approved work authorization, or the person's explicit request for that action when the client cannot ask for one |
| The same in the main checkouts | The person's explicit request for that action, and only as far as the client's own permissions go. A work authorization never covers them |
| Merge, or remove a leftover Feature with gm_merge | GrayMoon decides: the run waits for a person on the Agents page, or it runs under a standing approval the person switched on in GrayMoon |
| Force push, history rewrite, direct write to a default branch, protection bypass, credential changes, permission changes, releases, tags, destructive cleanup, tracker writes | Never part of ordinary work. Separate authority, or not at all |

Releases and additional paid actions require separate consent.

All of it goes through gm_ tools. Raw `git commit`, `git push` and `gh` merges are never used, also not when a gm_ tool refuses. When no gm_ tool can do the requested action, stop and say so.

## Work authorization

A work authorization lets one client commit and push in one Feature until a time. A person approves it on the Agents page in GrayMoon; the agent can only ask. In a workflow without a work item (refresh) the approved proposal in `.graymoon/<workflow id>/proposal.md` stands for the approved specification below, and the files and blob hashes it lists for `scope` (work-items.md, Without a work item).

1. **Probe.** Call gm_workspace_status with the Feature's folder as `path`. `elevatable` lists the operations this client may ask for; `authorization` shows a request or an approval that is already open. In the default view both stand beside `access`; in the contexts view they are inside it. When `elevatable` is missing or empty, stay interactive (below).
2. **Ask once, after the specification is approved** and in the Feature that holds it: gm_authorization with `action` request, `workspaceId`, `contextId` of the Feature and `operations`. Ask only for what the work needs; push includes commit. `hours` (1 to 8) shortens the default of 8. `note` tells the person which work item and approved scope this is for, in at most 500 characters.
3. **Go on working.** Tell the person once that the request is on the Agents page in GrayMoon. Planning, context and implementation need no commit right. Read the state before the first commit: `action` get with `authorizationId`. While it is `awaiting_approval`, do first what needs no commit; when nothing else is left, wait with `waitMs` (at most 45000), again until the state changes. An undecided request expires after about 30 minutes. If the person writes "approved" in the chat, point to the Agents page; only the state counts.
4. **Act on the state**, and follow `nextAction` when the answer carries one:

| State | Do |
|---|---|
| approved | Commit with gm_changes_commit and push with gm_publish in this Feature until `expiresAt`. Do not ask again for each operation. Write `authorization <id> approved at <time>` in the handoff note, with the time you saw it approved: GrayMoon does not return the time of the approval |
| denied | Stop committing and pushing. Ask the person what should change; do not repeat the request on your own |
| expired, after it was approved | Stop committing and pushing. When the approved specification and scope are unchanged and the work is not finished, ask again (step 5). Otherwise it has ended |
| expired, undecided | Commit and push stay parked. Tell the person once; do not repeat the request on your own. What needs no commit goes on; the gates wait for the commit |
| revoked | Stop. The person took it back; do not ask again unless they say so |
| closed | It was released. A new need is a new request |

5. **Ask again after an expiry.** The rule is: one new request for each expiry of an authorization that had been approved; never a second request for the same expiry; a request that expires undecided is never repeated by the agent. You know that it had been approved because you saw the state `approved` and wrote it in the handoff note; read the note before asking, also in a new session, and without that line do not ask. Check that the approved files still have the hashes in `scope` and that the work is not finished. Then send the request: the same Feature, the same `operations`, and a `note` that it continues the same work item. Write `re-request <id> sent for the expiry of <id>` in the handoff note at once. When it is denied or expires undecided, tell the person and leave commit and push parked.
6. **Release it** (`action` release, `authorizationId`) when an assumption is answered differently, when the approved scope or the specification changes, and when the work is done or abandoned. In a workflow without a work item a correction inside the same run, approved by the person as new hashes, keeps it: the commit rests on that approval, and the authorization is for commits in this Feature. Release it when the person does not approve the correction. A workflow without a work item that ends after validate, with the result committed in the Feature and not delivered, has ended too: a later push needs a new request or the person's explicit request. After a change, get the specification approved again first, then ask again.

The workflow step authorize-operations is done when the request is sent. It needs no request and no question when `elevatable` is empty (the person is asked at the first commit, see Interactive) or when an approved authorization is already open for the Feature: that one is used, also when it is older than the specification or proposal. The question of the approve step names it, so that the person can object.

An operation refused with `AuthorizationRequired` changed nothing. Read `missing`, `elevatable` and `nextAction`; ask or stop, never go around it.

GrayMoon does not check that committed content matches the approved specification. The specification and delivery reviewers do, with the evidence the test engineer writes for them (docs/work-items.md).

## Interactive

Without that capability the person decides each time. Commit or push only when the person explicitly asks for that action, once per request, through gm_ tools. "Fix it" or "finish it" is not such a request. When the client's own permissions do not allow the operation, GrayMoon refuses: report the refusal and stop.

## Merge

Merge after the readiness gate has passed for the current revisions. Start it with gm_merge. GrayMoon decides whether the run waits for a person on the Agents page or runs under a standing approval the person switched on in GrayMoon. The agent never decides this and never asks for it in the chat; when the run waits, say so and keep following it. A work authorization, an approved specification or a chat message never covers a merge. Follow the operation with gm_operation to the end. Required checks and branch protection stay in force. A partial merge stays partial: never replay what succeeded. Destructive cleanup is authorized separately.

## Efficient delivery

1. **Commit before the gates.** A task group whose tests pass, with its documentation, is one commit per repository in the Feature. The gates, scope-hashes first, run against committed revisions, so without permission to commit they wait.
2. **A finding leads to a new commit.** scope-hashes and the gates that looked at what changed run again for the new revision. In a refresh the rules of its workflow say which findings do.
3. **Commit the record.** The lead sets `gates-passed` with the last gate entries, and one commit in the workspace repository holds them (work-items.md).
4. **Push once.** The publish step is the push, the pull request and CI. gm_publish can commit dependency versions, and an update from upstream makes commits too: the affected gates run again for those revisions, and the record is committed again.

Nothing is written into a repository between the push and the merge when CI and the upstream check are clean.

No empty commits, no pushes only to start CI, no repeated successful operation.

## The profile's autonomy policy

`autonomyPolicy` in profile.json is a reviewed statement: the mode, why, and the evidence that contradicting Git rules were migrated and that enforcement was seen working. It grants nothing and it does not decide whether an authorization may be asked for; the probe does.

| Mode | Meaning |
|---|---|
| interactive (default) | The workspace has not yet reviewed and accepted autonomous work |
| supervised-autonomous | The workspace reviewed its Git rules, saw the enforcement work and accepted it |
| autonomous-delivery | The same, and the person switched on standing merge approval in GrayMoon |

The switch for standing merge approval exists only in GrayMoon. Naming the mode here does not turn it on, and when it is off a merge waits for a person whatever the mode says. Stricter repository instructions stay binding until they are reconciled.

## Limits

GrayMoon enforces this for operations that go through GrayMoon. An agent that runs git or gh itself is outside it; only the client's own permission rules and the protections on the remote stop that. Set both up before unattended work. Permissions are per client: two sessions of the same client share an authorization.
