---
name: gm-batch-scheduling
description: "Schedule a bounded queue of independently approved feature work items."
user-invocable: false
---

# Schedule a bounded queue of independently approved feature work items.

**Owns:** batch plan, queue status. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Agree concurrency, token/cost budget, authorization and test floor; use create-batch with per-feature root, item ID, dependencies and queue settings. Use batch-status to derive runnable/blocked/delivered items from actual feature records. Do not execute unapproved or dependency-blocked features. Dispatch independent ready work in isolated GrayMoon contexts, no shared mutable specs. Use gm-planning inside each item, gm-assumptions to park risk, gm-execution-recovery for checkpoints and gm-clean-delivery for independent gates. Stop dependent work if a feature fails; unrelated approved work may continue. Resume from batch file, revalidate actual contexts/receipts; report pending decisions and verification. Agent client supplies runtime; the utility never spawns agents.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.

Batch authorization identifies each approved feature and permitted operations; validate feature grants against scope, expiry and actual context. Do not infer merge consent from queue approval or mode. Park only unauthorized dependent work.
