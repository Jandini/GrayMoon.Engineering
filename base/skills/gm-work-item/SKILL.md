---
name: gm-work-item
description: "Maintain provider-neutral feature identity and lifecycle records."
user-invocable: false
---

# Maintain provider-neutral feature identity and lifecycle records.

**Owns:** work-item manifest. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Use a feature-owned UUID/slug and optional many-to-many external references. Create via the installed new-work-item command in the selected feature root. Keep state transitions, approvals, repository baselines, tasks, gates, assumptions, dispositions and receipts in the one manifest. Use transition with expected state, validate-delivery before delivery and status for read-only summaries. Do not rewrite status directly, maintain a shared mutable global backlog, claim tracker closure or approve your own record. Use gm-assumptions for decisions and gm-execution-recovery for checkpoints.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
