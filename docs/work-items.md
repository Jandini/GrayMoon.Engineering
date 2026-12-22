# Work items and recorded evidence

Work from the selected GrayMoon feature root. Use the installed utility after bootstrap:

    python .engineering/tools/engineering.py new-work-item --workspace . --slug compact-evidence --title "Compact evidence"
    python .engineering/tools/engineering.py status --workspace .
    python .engineering/tools/engineering.py scope-digest --item docs/engineering/work-items/compact-evidence

The manifest is feature-local. The lead records requirements, external tracker links, dependency DAG, repositories, revisions and approval evidence. Do not create a global task/status file. The utility reads and validates the manifest; edits to evidence and tasks are currently agent-guided and must be reviewed. Scope approval contains the digest from scope-digest plus approvedBy and evidence; never manufacture these. After actual user approval use:

    python .engineering/tools/engineering.py transition --item docs/engineering/work-items/compact-evidence --from awaiting-approval --to approved

Advance only through permitted transitions. Read the installed constitution and workflow. If user changes the approved requirements, record a renewed approval; stale digests block implementation and readiness. Use independent agents for spec and technical reviews. Gate records contain status, revisions (all affected source revisions), evidence and, for independent reviews, reviewedBy and implementedBy. Non-applicability requires reason and evidence; only designated gates allow it. Record dispositions for each working document, retaining necessary approvals and decisions. Validate before integration:

    python .engineering/tools/engineering.py validate-delivery --item docs/engineering/work-items/compact-evidence

Integration needs separately recorded authorization covering exact revisions. Use GrayMoon MCP only; after actual merges record integrated status, sourceRevision, mergedRevision and actual receipt per repository. Complete document dispositions, preserve retention evidence, and validate closure with --closure. Partial integration never becomes delivered. Do not delete feature worktrees without separate authorization.

The tool validates local records; it does not authenticate approval, execute tests, query live upstream/CI or enforce MCP permissions. The reviewer must verify those independently. Never treat a passing local validation as authority to merge.
