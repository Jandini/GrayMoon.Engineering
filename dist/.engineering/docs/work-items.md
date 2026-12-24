# Work items and recorded evidence

A work item is a folder of tracked files in the Feature's workspace checkout: `docs/engineering/work-items/<slug>/`. The records are written by hand. They are claims to be checked against their source (the person, Git, GrayMoon, CI); they grant nothing and nothing enforces them. There is no global status file.

## Start

1. Work in a Feature, so that the records travel with the change. Roles read the installed instructions of the Feature they work in (its `.engineering`, and `.claude/skills` or `.cursor/skills`), not those of the main checkouts, which can be older.
2. Copy `.engineering/templates/work-item/` to `docs/engineering/work-items/<slug>/`. The slug is the id; it may start with a tracker key.
3. Fill `work-item.json` against `.engineering/schemas/work-item.schema.json`. Only the lead writes this file; other roles report to the lead.

## work-item.json, record version 2

| Field | Content |
|---|---|
| recordVersion | 2. An unknown version is reported, never rewritten |
| id, title, created | The slug, a title, the date |
| status | One of the states in `.engineering/policies/policies.json`, `lifecycle` |
| links | Tracker items and other references |
| repositories | The repositories the work changes; `$workspace` for the workspace repository |
| scope | The approved files, each with its Git blob hash; who approved them, when, and where that was said |
| tasks | id, title, status, dependsOn, repository, evidence |
| assumptions | Open and answered decisions |
| gates | One entry per gate: status, the revision of each repository it ran against, who checked (`by`), who implemented what was checked (`implementedBy`), when, evidence |
| dispositions | What happens to each working document. One that needs a repository change after delivery is its own work item |

Pull requests, merged revisions and operation receipts are not copied into it: Git, GitHub and GrayMoon hold them.

## States

`lifecycle.states` in the policies lists the states that may follow each state. Read the file again before an edit and set only a state that is allowed from the current one. The workflow file orders the steps.

`gates-passed` is the last state: every gate of the record passed for the committed revisions. The lead writes it with the last gate entries, and it is committed before publish-and-revalidate. Whether the item is published, ready to merge, merging or delivered is read from GrayMoon and the remote. Use gm_operation and gm_workspace_status, and the pull requests when the Feature is gone. A record found on the target branch is therefore one whose workspace repository was merged; it does not say whether the other repositories were.

## Scope approval

Hash each file to be approved with `git hash-object <file>`, show the person the decision summary and those files, and record the answer in `scope` with the hashes. That approves the work. It is not permission to commit, push or merge: see git-autonomy.md.

The lead hashes the files again before implementation, and the test engineer for every revision that is reviewed (Evidence for the reviewers, below). A different hash means the approval is stale: go back to `awaiting-approval` and release the work authorization.

## Tasks

- A task runs only while the item is `implementing`, when all tasks it depends on are done and no open assumption parks it.
- `done` needs evidence.
- No cycles and no unknown ids. The planner checks this, the specification reviewer checks it again.
- After a scope change, look at each finished task again before relying on it.

## Assumptions

Record question, proposed answer, rationale, risk, reversibility, evidence (what is known so far, or that nothing is) and affected tasks. A low risk may continue. A medium risk continues only with `delegatedAuthority`. A high risk parks its tasks and everything that depends on them; without named tasks it parks all.

When it is settled, record how in `decision` and set the status:

| Status | Use |
|---|---|
| open | Not settled |
| approved | The person accepted the proposed answer |
| rejected | The person gave another answer, or evidence showed another one |
| resolved | Evidence settled it as proposed and no decision of the person was needed. Not for a high risk |

When it is rejected:

1. set the affected tasks and all that depend on them back to `pending` and remove their evidence;
2. remove all gates;
3. clear the approval in `scope` and set the item to `awaiting-approval`;
4. release the work authorization.

Git keeps the earlier state of the record. No assumption may be open at integration.

## Handoff note

`handoff.md` in the same folder says where the work stands: phase, next action, the revision of each repository, evidence and ids of GrayMoon operations. The work authorization has its own lines: `authorization <id> approved at <time>` and `re-request <id> sent for the expiry of <id>`. Rewrite it as a whole when a step ends and before a session ends, so that no line stays that is no longer true. For a workflow without a work item it is `.graymoon/<workflow id>/handoff.md` in the root of the Feature, never committed. Commit uncommitted work with permission, or describe it in the note; nothing else records it.

To resume, compare the note with gm_workspace_status, hash the approved files again, read the lines about the authorization and its state before asking for one, and follow an uncertain operation with gm_operation. Never repeat an uncertain change.

## Several work items

One Feature per work item, each with its own records and its own work authorization. A queue is a list in a document of the workspace repository: Feature, work item, dependencies. Its state is read from the work items.

## Evidence for the reviewers

The reviewers have no shell and cannot compute a hash or a diff. The test engineer, never the implementer, writes three files for the gate `scope-hashes`. That happens after the commit, before the reviews, and again for each new revision that is not only a commit of the record; the files are replaced.

| File | Where | Content |
|---|---|---|
| scope-hashes.txt | `evidence/` in the item's folder, committed with the record | Who computed it, the revision of each repository, and one line `path blob` for each file listed in `scope` |
| changed-files.txt | `.graymoon/work-items/<slug>/` in the root of the Feature, never committed | Per repository: its revision, the merge base, the base branch it is merged into, how many commits it is behind that branch, the changed files, and any uncommitted change |
| changes.patch | the same folder, never committed | Per repository: the patch against the merge base |

Without a work item only the last two files are written, to another folder and from other base revisions (Without a work item, below), and there is no scope-hashes.txt.

These two hold product source and must not enter the history of any repository. GrayMoon writes `.graymoon/.gitignore`, which ignores everything in that folder; the foundation does not deliver such a rule. The commands therefore ask Git first and write nothing when the folder is not ignored. These two files exist only on this machine; when they are missing, they are written again.

From the root of the Feature (on Windows, in Git Bash), after gm_workspace_refresh. Only reading Git commands are used. Without a work item set `W=` (empty) and `N=.graymoon/<workflow id>`, for example `N=.graymoon/refresh`, and give each entry of REPOS the base revision after a colon, `Product.A=origin/main:<revision>`; SLUG, BY and SCOPE are then not used.

REPOS has every writable repository of the workspace, changed or not, each with the Feature's base branch: the branch the Feature was created from and is merged into. `origin/main` is only the example. gm_workspace_status does not name that branch, and its `defaultBranch` can be another one, but it counts against it. The branch is the right one when `git rev-list --count HEAD..<branch>` gives `behindDefault` and `git rev-list --count <branch>..HEAD` gives `aheadOfDefault` (shown with `repositoryIds`).

```sh
SLUG=replace-me
BY=test-engineer
W=docs/engineering/work-items/$SLUG          # empty without a work item
N=.graymoon/work-items/$SLUG                 # .graymoon/<workflow id> without a work item
SCOPE="$W/spec.md $W/design.md"               # the paths in scope.files
REPOS=".=origin/main Product.A=origin/main"   # folder=base branch, without a work item folder=base branch:base revision; "." is the workspace repository
each() { for r in $REPOS; do d=${r%%=*}; t=${r#*=}; b=; case "$t" in *:*) b=${t#*:}; t=${t%%:*};; esac
  if [ -n "$W" ]; then b=$(git -C "$d" merge-base HEAD "$t") || { echo "no merge base: $d $t" >&2; return 1; }
  else b=$(git -C "$d" rev-parse --verify --quiet "$b^{commit}") && git -C "$d" merge-base --is-ancestor "$b" HEAD || { echo "no base revision in the history of HEAD: $r" >&2; return 1; }; fi
  "$1" || return 1; done; }
changed() { n=$(git -C "$d" rev-list --count "HEAD..$t") && echo "## $d revision $(git -C "$d" rev-parse HEAD) base $b branch $t behind $n" &&
  git -C "$d" diff --no-renames --name-status "$b" HEAD -- . &&
  s=$(git -C "$d" status --porcelain -- . ${W:+":(exclude)$W"}) &&
  if [ -n "$s" ]; then printf '%s\n' "$s" | sed 's/^/uncommitted /'; fi; }
patches() { o=; if [ -z "$W" ]; then o="--full-index --no-renames"; fi   # an index line with full hashes for each file
  echo "## $d"; git -C "$d" diff --no-ext-diff --no-color $o "$b" HEAD -- .; }
revisions() { echo "revision $d $(git -C "$d" rev-parse HEAD)"; }
hashes() { echo "by $BY"; each revisions && for p in $SCOPE; do h=$(git hash-object "$p") && echo "$p $h" || return 1; done; }
if git check-ignore -q "$N/changes.patch" && git check-ignore -q "$N/changed-files.txt"; then
  mkdir -p "$N" ${W:+"$W/evidence"} &&
  each changed > "$N/changed-files.txt" && each patches > "$N/changes.patch" &&
  { [ -z "$W" ] || hashes > "$W/evidence/scope-hashes.txt"; } &&
  c=$(grep -c '^## ' "$N/changed-files.txt") && echo "written $c repositories"
else echo "nothing written: Git does not ignore $N"; fi
```

The last line says how many repositories were written, for example `written 6 repositories`. Without it, or with another number than the writable repositories of the workspace, the evidence is incomplete. The gate passes when every hash is the one in `scope` and no line starts with `uncommitted`. Its entry names the revisions from scope-hashes.txt. Without a work item the gate passes when no line starts with `uncommitted`; there is no entry, and the test engineer reports the result with the revisions from changed-files.txt to the lead.

**What it proves:** the approved files had the approved content at that moment, and this is what the named revisions change. **What it does not prove:** that the person approved those files, that the change does what they say (the reviews judge that), that `by` really was someone else (names are claims), or anything about a later revision. Without a work item it proves that the content is the one proposal.md names: nothing shows that proposal.md is still what the person approved. GrayMoon does not read it.

## Without a work item

A workflow whose rules say that no work item is needed (refresh, and models when its change is reviewed) keeps its files in `.graymoon/<workflow id>/` in the root of the Feature: the handoff note, changed-files.txt, changes.patch and the files below. None of them is ever committed.

**proposal.md**, where the workflow keeps one (refresh), is the scope the reviewers compare with. It holds:

- who approved it and when, and what was explicitly not approved;
- the base revision of every writable repository: its head when the proposal was written. Commits the Feature already had before this run are named as outside the proposal and are not part of validate;
- every file the proposal changes, with the Git blob hash of its approved content (or `deleted`) and a short list of what changes in it;
- a list "checked and found current": the sections of the profile and the assessment that were checked and need no change.

The files are therefore prepared in full before the approve step, in `proposed/` in the same folder, and hashed with `git hash-object --path=<path in the repository> <prepared file>`, run in the repository they belong to. proposal.md is written after the approval, so the question of the approve step itself shows the files with their blob hashes and the list "checked and found current". After the approval they are copied unchanged; other content needs a new approval.

**Base.** The evidence is written from these base revisions, not from the merge base, so the patch holds exactly what this run, or its latest correction, changed. When the workflow keeps no proposal, the base is the head before its first commit. An update from upstream that comes in later is in the patch too: the lead adds its commit to those named as outside the proposal.

**Correction in the same run.** Before any of its records is written, proposal.md, changed-files.txt, changes.patch and receipts.txt of the earlier round are moved to `round-<n>/` in the same folder and stay there for reference; `proposed/` holds the files of the current round. The base revisions in the new proposal.md are the heads when it is written, so the evidence holds only the correction. It names the commits of the earlier rounds, with their ids, as approved earlier in this run, not as outside the proposal. Its list "checked and found current" says what was checked again and what is carried over from the earlier round.

**Check.** A reviewer compares the hash of each file with the second hash in its `index` line in changes.patch. Every file of the proposal is there with its approved hash, and no other file is, apart from what an update from upstream named there brought.

**receipts.txt.** Every proposed statement that cannot be checked by reading files in the Feature needs a receipt here: output of `gh`, of a gm_ tool or of a client's command, a hash, a size or a count, and a commit id or date that is cited as evidence. A receipt is the command as it was run and its unshortened output. It is written before the approve step.

## Gates

The gate names and the ones that may be `not-applicable` (with a reason) are in `.engineering/policies/policies.json`, `gates`; workflow extensions add their own. The gates run against committed revisions (git-autonomy.md, Efficient delivery). `ci` and `upstream`, listed under `checkedAfterPublish`, have no entry in the record: they can only be known after the push. At ready-for-integration the delivery reviewer checks, reports to the lead and writes nothing:

- every gate passed and names the current revision of every repository, as gm_workspace_status reports it (it shows the first 12 characters);
- CI passed for the published revisions, as gm_ci reports it, or the workspace has none; and the upstream-drift step found nothing that needs rework;
- evidence/scope-hashes.txt has the hashes recorded in `scope`, for those revisions;
- in the gates listed under `independentReviewer`, `by` is not `implementedBy`;
- all tasks are done, no assumption is open, and none with high risk has the status `resolved`;
- spec.md, design.md, plan.md and every other working document has a disposition (promote, retain, retire, not-applicable), and delivery.md is filled in.

**The record's own commits.** Writing a gate entry changes the workspace repository, so its revision always moves on. A later commit there leaves the gates valid when it changes only files in the item's folder and none listed in `scope`. The test engineer shows it to the reviewer with `git diff --name-only <revision in the gate> HEAD` and does not write the answer to a file. In every other repository the revisions must be the same.

## Close

When every gate of the record has passed, the lead completes the entries and dispositions and sets `gates-passed`. That commit is the last one of the record and goes out with the push of the publish step. When the delivery reviewer then reports ready, the merge starts with gm_merge; GrayMoon decides whether it waits for a person (git-autonomy.md). A finding instead leads back to `implementing`, a new commit and the affected gates.

After the merge nothing is written into a repository. The delivery reviewer reads the result with gm_operation and gm_workspace_status; the lead tells the person, updates the tracker where the profile asks for it, and releases the work authorization if it is still open. Partial integration is not delivered. A disposition that needs a repository change after delivery is its own work item. Destructive cleanup and tracker closure are separately authorized.

No deletion until retention and integration are verified. Preserve approved source copies when required, not just transient Git commits.
