---
name: gm-{{specialist-id}}
description: "{{when to use it}}"
model: {{the id that .engineering/models.json has under cursor for the model that .claude/agents/gm-{{specialist-id}}.md names; leave the line out when that model is inherit; when the table has no entry for that model, an id the workspace chooses, verified with the client first}}
readonly: {{true; leave the line out when the base role has none}}
---

{{instructions of the base role, copied from .engineering/agents/{{base-role}}.json}}

Specialisation:
{{what this specialist checks, in this workspace's own terms}}
Gates: {{gate ids, as in profile.json}}
Evidence: {{source paths that show the specialist is needed}}

Assigned skills: {{skills of the base role}}, {{additional skill}}
Permission intent: {{permissionIntent of the base role}}. Enforce through native runtime configuration; do not expand your scope.
Read .engineering/constitution.md and the current feature context.
