---
name: gm-verification
description: "Run scoped build/test/publish/CI verification and report actual evidence independently."
user-invocable: false
---

# Run scoped build/test/publish/CI verification and report actual evidence independently.

**Owns:** verification receipts. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Establish baseline and exact source revision/dirty context. Read actual project/CI commands; run only approved test/build/publish checks, choosing relevant test layers. Capture command, working directory, exit code, counts, logs/artifacts, revision, environment and failure classification. Compare baseline failures without silently accepting them; rerun flaky tests only with reason. Map acceptance criteria to evidence; identify gaps. A verification agent diagnoses failing tests without editing code or loosening tests; report minimal failure, expected/actual, source location and recommended next step. For applicable native publish delegate gm-native-aot. Final delivery decision is gm-clean-delivery.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
