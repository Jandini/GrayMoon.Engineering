# Skill ownership and composition

There are 29 capability skills (26 core and 3 conditional). Each owns one output, defined in skill-ownership.json; a workflow entrypoint is not a capability skill. Conditional skills are installed everywhere and used only when the profile lists them. Workflow entrypoints use the workflow names. The same capability may serve multiple roles, but only one skill owns that responsibility.

| Capability | Owns | Selection |
|---|---|---|
| gm-workspace-discovery | inventory/coverage | Core |
| gm-code-intelligence | symbol/source evidence | Core |
| gm-architecture | architecture/ownership map | Core |
| gm-requirements | specification and design approval | Core |
| gm-work-item | work-item record | Core |
| gm-planning | task graph | Core |
| gm-impact | impact and semantic drift report | Core |
| gm-tdd | implementation and regression tests | Core |
| gm-debug | root-cause report | Core |
| gm-verification | verification receipts | Core |
| gm-spec-review | specification review | Core |
| gm-code-review | technical review | Core |
| gm-documentation | document changes and dispositions | Core |
| gm-clean-delivery | readiness/closure decision | Core |
| gm-graymoon-operations | operation receipts | Core |
| gm-context | context package | Core |
| gm-assumptions | assumption/decision records | Core |
| gm-execution-recovery | handoff notes | Core |
| gm-batch-scheduling | batch plan, queue status | Core |
| gm-sdk-research | research evidence | Core |
| gm-dotnet | technology guidance | Core |
| gm-knowledge-refresh | refresh proposal | Core |
| gm-engineering-evaluation | evaluation report | Core |
| gm-workspace-assessment | evidence-backed assessment and improvement backlog | Core |
| gm-skill-authoring | skill proposal | Core |
| gm-model-selection | model choice and check | Core |
| gm-native-aot | AOT evidence | Conditional |
| gm-dotnet11 | version-specific compatibility guidance | Conditional |
| gm-tracker | tracker reference/receipt | Conditional |

## Consolidation

- Impact owns initial impact, parallel-feature conflicts and upstream semantic drift. Planning owns the task DAG and exclusive writer assignments.
- Requirements own approved intentions; specification review checks them. Code review checks technical correctness. Verification executes tests, not fixes.
- Architecture discovers the current model; Documentation Steward reconciles actual changes; Clean Delivery independently verifies all outcomes; Refresh proposes profile/knowledge updates.
- Context Manager owns context retrieval and task packets. Execution Recovery owns durable handoffs. Assumption Management owns decisions; Work Item owns the state; Batch Scheduling owns the queue.
- GrayMoon Operations delegates actual operational steps to GrayMoon.Skills and MCP. Do not duplicate those skills.
- .NET baseline, Native AOT and .NET 11 separate baseline from conditional specialist guidance. SDK Research verifies external facts instead of inventing API compatibility.
- Superpowers, Spec Kit, official .NET and Usualexpat snapshots are inert reference material, not competing installed skills.

Add a custom workspace capability only if a distinct domain-specific output is justified; otherwise add context/specialization to an existing owner. Evaluate semantic overlap using positive/negative activation tests, not just name uniqueness.

Workspace Assessment consumes existing specialist outputs and owns only prioritization and consolidated recommendations. It does not perform Git operations, grant authority or replace architecture/verification/evaluation.
