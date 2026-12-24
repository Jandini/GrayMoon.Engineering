---
name: gm-workspace-assessment
description: Synthesize existing specialist findings into a prioritized workspace engineering assessment and improvement backlog.
user-invocable: false
---

# Workspace engineering assessment

**Owns:** evidence-backed improvement recommendations and prioritization, not discovery, architecture design, implementation, policy authorization or Git operations.

Read docs/workspace-assessment.md (under ${CLAUDE_PLUGIN_ROOT}/foundation in an installed profile). Consume existing inventory, graph/source findings, documentation/instruction audit, dependency/CI/test evidence, impact analysis and evaluation results. Cover every domain, including Git autonomy and delivery. Identify strengths, confirmed issues, hypotheses and coverage gaps. Compare costs and risks before suggesting consolidation. Common configuration does not justify merging repositories or introducing shared build dependencies.

For each finding record source owner/path/revision or observed receipt, affected repositories, confidence, expected benefit, effort, risk, dependencies and disposition (propose, defer or retain; done is set by a refresh for a finding that was resolved after the assessment). Write .engineering/workspace-assessment.json against schemas/assessment.schema.json, with stable local IDs. Keep findings local. Prioritize independently actionable maintenance proposals, preserving standalone operation and active feature pins. Recommend an autonomy mode and explicit migration of contradictory legacy Git rules; use docs/git-autonomy.md. Never change policy, execute Git mutations or create remote tracker items during assessment. No new permissions arise from a recommendation. Present a decision inbox and evidence-backed backlog; convert only separately authorized improvements to work items using gm-work-item.
