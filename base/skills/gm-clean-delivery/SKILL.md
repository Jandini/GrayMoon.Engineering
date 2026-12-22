---
name: gm-clean-delivery
description: "Independently verify pre-integration gates and post-integration closure."
user-invocable: false
---

# Independently verify pre-integration gates and post-integration closure.

**Owns:** readiness/closure decision. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Verify exact approved scope and source revision evidence for tests/build/CI, independent reviews, applicable native publish, architecture, decisions, document dispositions and current upstream. Require evidence for each mandatory gate and justification for permissible non-applicability. Inspect actual validate-delivery output from an authorized lead or run it in a verified constrained runtime; check actual external receipts separately. Before merge, verify integration authorization and no unresolved decisions or drift. After all required repo PRs integrate, verify receipt/source/merged revision mapping, retention and finalized dispositions, then validate closure. Partial integration stays open; tracker and destructive cleanup are separate. Do not implement, rewrite docs or execute merge yourself.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.

Check revision-bound integration authority: explicit human approval or binding derived from still-valid autonomous-delivery grant covering every affected repository. No scope extension or gate waiver. Check actual runtime authority before mutations; closure verifies historical receipts without pretending expired grants authorize further operations.
