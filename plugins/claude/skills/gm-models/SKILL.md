---
name: gm-models
description: "Choose the model of each agent from what the clients offer, highest first, with fallbacks"
disable-model-invocation: true
---

`<foundation>` in this and every skill and document of the plugin is ${CLAUDE_PLUGIN_ROOT}/foundation. A path in those texts that starts with docs/, schemas/, templates/, policies/ or catalogue/ is in that folder. It is read-only: never write there.

First compare foundation.version in .engineering/profile.json with version in ${CLAUDE_PLUGIN_ROOT}/foundation/foundation.json. When they differ, or the profile is missing, stop and report it: this workspace was not approved for these instructions.

Start the role of a step as the agent gm-engineer:gm-<role>. When agentOverrides in the profile names .claude/agents/gm-<role>.md, start gm-<role> instead; a specialist is gm-<id>. Pass the model that models.claude in the profile names for it as the model of the call, and none for inherit. In the prompt give the real path of <foundation>, because the capability skills and a workspace agent do not know it. When an agent cannot be started, or its model is refused, stop and report it; do not take the role yourself and do not use another model.

Read ${CLAUDE_PLUGIN_ROOT}/foundation/constitution.md, .engineering/profile.json and ${CLAUDE_PLUGIN_ROOT}/foundation/workflows/models.json. Apply this workspace's extensions as you read: for each entry of workflowExtensions in profile.json whose workflow is "models", insert its step directly after the step its `after` names, in profile order. An extension adds a step and never replaces one; when its anchor step does not exist, stop and report it. Then follow the steps and roles in order, using the assigned capability skills. Resolve the actual feature context; never treat command invocation as scope, commit, push or integration approval. A step with requiresHuman true waits for the person's answer in the conversation. A step with authority graymoon is decided in GrayMoon, never in the conversation: authorize-operations sends the request with gm_authorization and the work goes on, and it needs no request when `elevatable` is empty or an approved authorization is already open; integrate starts gm_merge, and GrayMoon decides whether the run waits for a person. When the workflow delivers a work item, keep its records as ${CLAUDE_PLUGIN_ROOT}/foundation/docs/work-items.md says; a workflow whose rules say that no work item is needed keeps none. Preserve evidence. Stop or park blocked dependencies.
