---
name: gm-execution-recovery
description: "Persist and validate resumable task checkpoints and execution events."
user-invocable: false
---

# Persist and validate resumable task checkpoints and execution events.

**Owns:** checkpoints and event stream. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Use the local checkpoint command after every meaningful completed step, before/after authorized mutation and at session handoff. Record feature context, exact repo revisions, task/phase, evidence and operation receipts, next action, model/tokens/duration when available. Emit structured events using record-event. On resume compare real workspace context, HEAD and dirty state, re-evaluate scope digest, current receipts and upstream drift. If uncertain whether a mutation succeeded, inspect GrayMoon operation recovery and actual state; never replay blindly. Use recovery status to choose completed/blocked/remaining work. Return compact handoff; no scheduler or background promise.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
