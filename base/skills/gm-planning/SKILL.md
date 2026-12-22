---
name: gm-planning
description: "Decompose approved scope into executable dependency-aware tasks."
user-invocable: false
---

# Decompose approved scope into executable dependency-aware tasks.

**Owns:** task graph. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Use approved requirements, design and impact evidence; each task names stable ID, owning repo/paths/symbols, dependencies, criterion IDs, expected tests and output. Construct an acyclic task DAG; validate missing deps and conflicts. Assign disjoint write ownership to simultaneous agents, serialize overlapping paths, keep an independent reviewer separate. Let task readiness depend on completed prerequisites and parked decisions; do not expand scope. Return critical dependencies and integration order. Cross-feature compatibility is owned by gm-impact.

Use ready-tasks and task-transition to enforce dependencies and evidence, with one lead responsible for record edits.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
