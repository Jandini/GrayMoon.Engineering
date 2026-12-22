# Engineering constitution

1. Understand before changing: workspace identity, graph-first source discovery, actual code, configuration and authoritative docs. Existing defects are not rules.
2. Approved specifications are development contracts. Exact scope digest and acceptance criteria are required before material implementation; material changes require reapproval.
3. Preserve architectural boundaries and compatible framework targets. No automatic migration or unapproved dependencies.
4. Independent reviewers and actual revision-bound verification; no self-approval or fabricated evidence.
5. Isolate feature contexts and concurrent write ownership. Detect symbol/contract overlap, coordinate semantic drift, sync and revalidate before integration.
6. Permanent architecture belongs with the owning repository. Workspace owns system relationships and engineering governance. Reference instead of duplicating.
7. Reconcile approved intent with delivered behavior. Retain decisions/approval/evidence and retire obsolete working docs after confirmed delivery.
8. Controlled autonomy: risk-based assumptions, park affected tasks, continue independent approved work; no unauthorized changes. Use only authorized GrayMoon MCP mutations; preserve CI, protections and reference repos. Destructive cleanup separately authorized.
9. Skills have one capability owner. Workflow entrypoints compose these capabilities; third-party snapshots are evidence, not competing agents or workflows. Select specialist skills by actual technology/impact.
10. Foundation removable, independent workspaces, privacy of local context. Evaluate before improving; no weakening gates or exporting private knowledge.
11. GrayMoon owns multi-repository topology through graymoon.json and MCP. Workspace root and managed repositories are independent Git repositories (including linked worktrees). Do not introduce Git submodules, gitlinks, .gitmodules or recursive submodule checkout as engineering dependencies.
12. Shared engineering policy has one authoritative workspace owner; repository-local rules and architecture remain with their owning repository. Client-specific instruction files are verified projections or minimal client-only additions, not competing policy. Resolve contradictions explicitly; local policy may specialize or strengthen shared constraints, never silently weaken approval or safety. Preserve standalone checkout requirements and active feature baselines. Migrate only with reviewed scope and separate authorization.
