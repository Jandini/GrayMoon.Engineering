---
name: gm-impact
description: "Assess initial, parallel and upstream-drift impact across code, contracts and docs."
user-invocable: false
---

# Assess initial, parallel and upstream-drift impact across code, contracts and docs.

**Owns:** impact and semantic drift report. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Modes: initial — locate affected repos, symbols, consumers, contracts, AOT targets and docs; parallel — compare declared domains, path/symbol/contract changes and incompatible assumptions across active feature contexts; upstream-drift — compare pinned baseline to latest upstream source, feature changes and authoritative docs. Use Git diffs and graph evidence, then verify source and runtime boundaries. A clean textual merge is not proof of semantic compatibility. Mark severity, dependencies, approvals and gates invalidated by drift; recommend rework/coordination instead of global repository locking. Never sync or merge via this skill; use gm-graymoon-operations only when authorized.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
