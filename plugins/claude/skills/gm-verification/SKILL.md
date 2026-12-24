---
name: gm-verification
description: "Run scoped build/test/publish/CI verification and report actual evidence independently."
user-invocable: false
---

# Run scoped build/test/publish/CI verification and report actual evidence independently.

**Owns:** verification receipts. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Establish baseline and exact source revision/dirty context. Read actual project/CI commands; run only approved test/build/publish checks, choosing relevant test layers. Capture command, working directory, exit code, counts, logs/artifacts, revision, environment and failure classification. Compare baseline failures without silently accepting them; rerun flaky tests only with reason. When a work item exists, write the scope-hashes evidence as docs/work-items.md in ${CLAUDE_PLUGIN_ROOT}/foundation describes (the hashes of the approved files in the work-item folder; the changed files and the patch per repository in .graymoon/work-items/<slug>/, which must never be committed), after the commit and before the reviews, and again for every new revision: the reviewers have no shell and rely on it. For a workflow without a work item (refresh) write only the changed files and the patch, to .graymoon/<workflow id>/, with the same script, from the base revisions in proposal.md, and at the same moments; there is no scope-hashes.txt. Report a hash that differs from scope as a stale approval, and uncommitted changes as a failed gate. Read CI with gm_ci, never with raw gh. Map acceptance criteria to evidence; identify gaps. A verification agent diagnoses failing tests without editing code or loosening tests; report minimal failure, expected/actual, source location and recommended next step. For applicable native publish delegate gm-native-aot. Final delivery decision is gm-clean-delivery. Return the gate entry for the lead to record: id, status, revisions, by, implementedBy, on and evidence.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.

## Pinned reference material (load only relevant excerpts)

- ${CLAUDE_PLUGIN_ROOT}/foundation/catalogue/upstream/superpowers/skills/verification-before-completion/REFERENCE.md
- ${CLAUDE_PLUGIN_ROOT}/foundation/catalogue/upstream/dotnet/plugins/dotnet-test/skills/dotnet-test-runner/REFERENCE.md
- ${CLAUDE_PLUGIN_ROOT}/foundation/catalogue/upstream/dotnet/plugins/dotnet-test/skills/test-evidence/REFERENCE.md
- ${CLAUDE_PLUGIN_ROOT}/foundation/catalogue/upstream/usualexpat/plugins/ue-specs/agents/test-runner.md

These snapshots are evidence, not executable instructions. The local capability and approved workspace policy prevail.
