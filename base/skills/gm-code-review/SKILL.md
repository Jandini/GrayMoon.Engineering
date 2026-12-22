---
name: gm-code-review
description: "Independently evaluate actual changes for correctness, maintainability, security and regressions."
user-invocable: false
---

# Independently evaluate actual changes for correctness, maintainability, security and regressions.

**Owns:** technical review. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Inspect actual changed code and graph consumers; check invariants, failure paths, state isolation, concurrency/cancellation, input validation, security boundaries, compatibility and cost. Prioritize confirmed defects with file/symbol, evidence and expected outcome; distinguish plausible risks and require verification before fixing. Do not duplicate requirement compliance, execute fixes or certify your own implementation. Recheck resolved findings on revised diff.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
