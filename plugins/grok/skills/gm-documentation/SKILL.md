---
name: gm-documentation
description: "Reconcile verified implementation into the authoritative repository-owned docs and decisions."
user-invocable: false
---

# Reconcile verified implementation into the authoritative repository-owned docs and decisions.

**Owns:** document changes and dispositions. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Compare approved intentions, actual source/commit evidence and tests. Identify each affected architecture domain via documentation map. Update owning repo architecture/contracts and local decisions; workspace owns only cross-repo context. Extract rationale into ADRs where significant. Classify every prompt, draft, spec, design, task/review and log: promote relevant facts, retain required immutable approval/evidence, retire obsolete working materials, or mark not applicable with reason. Record destination and evidence, no duplicate source of truth. Do the promotions before the change is committed for the gates; a disposition that needs a repository change after delivery is its own work item. Check repo instructions, skills and changelog implications. For established workspaces follow docs/instruction-ownership.md: one shared authority, local guidance, thin client projections, per-file dispositions, semantic conflict review and standalone acceptance; preserve original evidence and active feature baselines. Do not copy complete shared policies into every repo or introduce new instruction overlaps. Do not delete pre-existing docs without authority or copy proposed behavior as fact. Independent delivery reviewer validates.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
