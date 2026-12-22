# Work items and recorded evidence

Run from the selected GrayMoon feature root. The installed utility is `python .engineering/tools/engineering.py`; below use ENGINEERING to denote that command. Keep one feature-owned work-item.json, no global mutable status document. A local validation confirms recorded data only; independently verify actual approvals, CI and tool receipts.

## Start and approve

    ENGINEERING new-work-item --workspace . --slug compact-evidence --title "Compact evidence"
    ENGINEERING status --workspace .
    ENGINEERING scope-digest --item docs/engineering/work-items/compact-evidence

Add repository identities, planned tasks, source revision map and optional external Jira/GitHub references. Use the templates and stable acceptance criterion IDs. After user approval of exact spec/design digest, record scope approval with digest, approvedBy and actual evidence. Use transition --item <folder> --from draft --to awaiting-approval, then approved. Do not write status directly. Lead manages record; workers do not edit shared state concurrently.

## Execution

    ENGINEERING ready-tasks --item <folder>
    ENGINEERING task-transition --item <folder> --id <task> --from pending --to running
    ENGINEERING task-transition --item <folder> --id <task> --from running --to done --evidence <receipt>

Work-item status must be implementing with valid scope approval. Task readiness is dependency- and assumption-aware. Completion requires evidence and is bound to scope digest. Record failure/park states rather than falsely checking a task. If scope changes, obtain reapproval and explicitly revalidate affected completed tasks/gates.

## Assumptions and context

Record JSON with question, proposedAnswer, rationale, reversibility, risk, affectedTasks, affectedCriteria (optional), and delegatedAuthority only for approved medium-risk decisions. Use:

    ENGINEERING record-assumption --item <folder> --record <json-file>
    ENGINEERING resolve-assumption --item <folder> --id <id> --decision approved --evidence <actual-user-decision>

Use rejected or --changed-answer for changed decisions: affected work is reopened, obsolete evidence retained and approvals invalidated. Unresolved high risk parks affected tasks and their dependent closure. Empty affected scope blocks all tasks. Independent approved work can continue; all open assumptions must be reviewed before integration. Low/medium decisions do not expand approved scope.

    ENGINEERING project-context --item <folder> --summary <reviewed-summary.md>
    ENGINEERING check-projection --item <folder>

Projection binds a concise source-linked summary to the authoritative scope digest, not a new specification.

## Checkpoints, progress and batches

Checkpoint record: phase, nextAction, evidence, operationReceipts (array). Run `ENGINEERING checkpoint --workspace . --item <folder> --record <json-file>` and retain returned ID. Resume with `ENGINEERING resume-check --workspace . --item <folder> --checkpoint <id>`; checks feature identity, source revisions, working-tree fingerprint and current scope. Independently inspect live GrayMoon receipts before resuming uncertain operations; never replay blindly.

Event JSON: step, status (started/passed/failed/blocked/parked), optional phase/task/model/tokens/durationMs/evidence/summary. Run record-event --item <folder> --record <json-file>; execution-status --item <folder> derives step states and reported usage. Do not fabricate progress or ETA.

Batch record: authorizationEvidence, testFloor, budget, maxParallel, items (each id, workspace feature root, slug, dependsOn array of feature IDs). Store in local .engineering/local/batches; create-batch --record <json-file> --out <batch-file> and batch-status --batch <batch-file>. Only approved, dependency-ready work is a dispatch candidate; the agent client controls actual execution, concurrency, tool permissions and budget. Check architectural overlaps and actual context before dispatch.

## Clean Delivery

Run validate-delivery --item <folder>. Gate records: status, scopeDigest, revisions, evidence; independent review additionally reviewedBy and implementedBy. Only designated gates permit reasoned not-applicable. Record explicit dispositions for spec.md, design.md and plan.md plus every other working artefact (promote/retain/retire/not-applicable) and evidence. No deletion until retention and integration verified. Preserve approved source copies when required, not just transient Git commits. Verify actual delivery.md content and architecture updates independently. Integration approval covers exact revisions and scopeDigest and contains approvedBy/evidence.

Use authorized GrayMoon MCP, preserve protections/CI. Record integrated status, sourceRevision, mergedRevision and actual receipt for every required repository, including workspace documentation when it participates. Partial integration is not delivered. Record retentionEvidence and finalized dispositions; validate-delivery --closure; transition integrating -> delivered. Final delivery/closure records may need their own authorized workspace documentation commit after product integration: do not invent a circular self-referencing commit hash. Destructive worktree cleanup and tracker closure require separate policy/authority.

See constitution and workflow JSON for all stages. The utility is not an authenticated workflow engine; all approval and receipt records require actual external verification.

## Scoped autonomy

Read docs/git-autonomy.md. Existing exact-revision integration approval remains supported. In approved autonomous-delivery work, record actual user-approved approvals.workflow grant and use check-operation for each mutation. After readiness, bind-integration binds exact verified revisions to original grant; no inferred new human approval. Recheck live GrayMoon context/permissions and expiry before each mutation. Changed scope, repository set or profile requires renewed grant. Separate cleanup/release/permission authority; no raw Git fallback.
