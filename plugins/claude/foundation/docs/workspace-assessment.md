# Workspace engineering assessment

The Engineering Lead synthesizes evidence from existing capability owners. Mandatory on first bootstrap, repeatable via /gm-assess. Read-only discovery, not a mandate to reorganize. Preserve strengths and compare alternatives. Partition large workspaces by architectural domain; prefer CodeGraph and verify material claims in actual source/configuration. Unavailable data is a gap, not absence of problems.

| Domain | Evidence and questions |
|---|---|
| architecture | Repository boundaries, layering, contracts, coupling; reuse graph/architecture findings. |
| instructions | Duplicate/divergent client rules, ownership, skills, standalone operation. |
| documentation | Current architecture, proposals, research, stale working docs; preserve valuable reference material. |
| build-ci | Effective build configuration, CI definitions and recent runs, repeated work, caching, unnecessary pushes/builds/publication; preserve independent buildability. |
| dependencies | Package/project references, versioning, ordering, bottlenecks; no speculative consolidation. |
| testing | Test layers, required checks, baseline failures, integration datasets, applicable native publish; distinguish gaps from unavailable evidence. |
| ai-readiness | Graph coverage/freshness, context budget, skills, native client discovery and permissions. |
| parallel-delivery | Feature isolation, overlap, dependency DAG, drift, partial integration recovery. |
| governance | Requirement/approval authority, verification, documentation reconciliation, tracker and evidence. |
| git-autonomy | Existing Git rules, actual runtime restrictions, CI cost, approval migration and capability gaps; follow git-autonomy.md. |

Write .engineering/workspace-assessment.json from templates/workspace-assessment.json, against schemas/assessment.schema.json; each area has status assessed or limited, evidence, strengths or explicit none established, and limitations. Findings have unique slug IDs, area, classification (confirmed, recommendation, hypothesis), repository scope, evidence, benefit, effort, risk, priority, dependencies, approach and disposition (propose/defer/retain/done). `done` means that the finding was resolved after the assessment: a refresh sets it, the evidence shows what resolved it and at which revision or date, `approach` is rewritten to say what was done, and the rest of its text, also risk and benefit, describes the present state. It no longer depends on an open finding, and no open finding names it in dependsOn. Other text that the refresh makes wrong is corrected in the same refresh. An assessment that is written new has no done findings. Confirmed findings need concrete evidence. Hypotheses need verification before remediation. Record the repository revisions it was made from; they are information, a later commit does not invalidate it. No invented metrics or costs. Keep private findings in the workspace.

Present a concise assessment, prioritized improvement backlog and decision inbox with detailed local evidence. Include gitPolicy recommendation and legacy-rule migration. Defer nonblocking improvements if desired; install the interactive profile. No external issue creation, CI edits, moves or restructuring during assessment. Only separately approved proposals become normal provider-neutral engineering work items. Apply canonical shared policy before migrating local adapters. Reassess affected areas incrementally; track before/after metrics where available.

A filled-in record is not proof of its conclusions or of runtime enforcement.
