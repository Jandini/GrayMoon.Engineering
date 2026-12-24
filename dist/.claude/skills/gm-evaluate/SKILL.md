---
name: gm-evaluate
description: "Evaluate engineering effectiveness and recommend improvements"
disable-model-invocation: true
---

Read .engineering/constitution.md, .engineering/profile.json and .engineering/workflows/evaluate.json. Apply this workspace's extensions as you read: for each entry of workflowExtensions in profile.json whose workflow is "evaluate", insert its step directly after the step its `after` names, in profile order. An extension adds a step and never replaces one; when its anchor step does not exist, stop and report it. Then follow the steps and roles in order, using the assigned capability skills. Resolve the actual feature context; never treat command invocation as scope, commit, push or integration approval. A step with requiresHuman true waits for the person's answer in the conversation. A step with authority graymoon is decided in GrayMoon, never in the conversation: authorize-operations sends the request with gm_authorization and the work goes on, and it needs no request when `elevatable` is empty or an approved authorization is already open; integrate starts gm_merge, and GrayMoon decides whether the run waits for a person. When the workflow delivers a work item, keep its records as .engineering/docs/work-items.md says; a workflow whose rules say that no work item is needed keeps none. Preserve evidence. Stop or park blocked dependencies.
