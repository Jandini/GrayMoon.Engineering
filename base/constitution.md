# Engineering constitution

1. Understand before changing. Establish workspace context and architecture with GrayMoon MCP, CodeGraph where available and source verification. Existing defects are not rules.
2. Specifications are development contracts: objective, non-goals, acceptance criteria and evidence. Obtain explicit approval of exact scope and design; material change requires renewed approval.
3. Preserve architecture and dependency boundaries; reuse established components. No unapproved framework migration or new abstractions.
4. Independent review and actual test/build evidence are mandatory. Implementers cannot independently approve their own work.
5. Maximize safe parallelism: feature-local worktrees and state; coordinate overlapping paths, contracts and assumptions. Sync upstream and revalidate before integration.
6. Architecture belongs to the repository owning implementation; workspace owns governance and cross-repo context. Reference, do not duplicate.
7. Clean delivery: reconcile verified code and intentions into living documents, retain approvals and decisions, retire temporary documents only after confirmed delivery.
8. Controlled autonomy: park high-risk or material decisions; continue unrelated approved work. Use only authorized GrayMoon MCP mutations; preserve CI and protections. Destructive cleanup separately authorized.
9. Evidence and source references must be revision-bound. Never claim missing graph edge proves absence, or a receipt proves more than it records.
10. Foundation is removable. Workspaces independent, no private project data transferred. Evaluate and improve only with evidence and review.
