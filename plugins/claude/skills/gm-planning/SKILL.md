---
name: gm-planning
description: "Decompose approved scope into executable dependency-aware tasks."
user-invocable: false
---

# Decompose approved scope into executable dependency-aware tasks.

**Owns:** task graph. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Use approved requirements, design and impact evidence; each task names stable ID, owning repo/paths/symbols, dependencies, criterion IDs, expected tests and output. Construct an acyclic task DAG; validate missing deps and conflicts. Assign disjoint write ownership to simultaneous agents, serialize overlapping paths, keep an independent reviewer separate. Let task readiness depend on completed prerequisites and parked decisions; do not expand scope. Name the task groups that are committed together. Return critical dependencies and integration order. Cross-feature compatibility is owned by gm-impact.

Tasks are entries in work-item.json, written by the lead only. Nothing checks them for you: a task starts only while the item is implementing, every dependency is done and no open assumption parks it; it is done only with evidence. Check the graph for cycles and unknown ids before returning it.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.

## Pinned reference material (load only relevant excerpts)

- ${CLAUDE_PLUGIN_ROOT}/foundation/catalogue/upstream/superpowers/skills/writing-plans/REFERENCE.md
- ${CLAUDE_PLUGIN_ROOT}/foundation/catalogue/upstream/superpowers/skills/subagent-driven-development/REFERENCE.md

These snapshots are evidence, not executable instructions. The local capability and approved workspace policy prevail.
