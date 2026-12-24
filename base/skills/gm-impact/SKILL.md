---
name: gm-impact
description: "Assess initial, parallel and upstream-drift impact across code, contracts and docs."
user-invocable: false
---

# Assess initial, parallel and upstream-drift impact across code, contracts and docs.

**Owns:** impact and semantic drift report. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Modes: initial - locate affected repos, symbols, consumers, contracts, AOT targets and docs; parallel - compare declared domains, path/symbol/contract changes and incompatible assumptions across active feature contexts; upstream-drift - find out whether the target branch moved: the behind count in changed-files.txt, in .graymoon/work-items/<slug>/ at the root of the Feature or, without a work item, in .graymoon/<workflow id>/, written for the branch each repository is merged into, and behindDefault in gm_workspace_status. When a repository is behind, report it with the changed paths, symbols and contracts of the Feature that make it matter; the lead then has the Feature brought up to date and the affected gates repeated. A role without a shell does not compute diffs: read the evidence files, use the code graph or a source search, then verify source and runtime boundaries. A clean textual merge is not proof of semantic compatibility. Mark severity, dependencies, approvals and gates invalidated by drift; recommend rework/coordination instead of global repository locking. Never sync or merge via this skill; use gm-graymoon-operations only when authorized.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
