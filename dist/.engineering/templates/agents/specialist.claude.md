---
name: gm-{{specialist-id}}
description: "{{when to use it: activation, as in profile.json}}"
model: {{the model of this specialist under models.claude in .engineering/profile.json}}
tools: {{the tools line of .claude/agents/gm-{{base-role}}.md, plus exact read-only MCP tool names; leave the line out when the base role has none}}
skills:
  - {{each skill of the base role}}
  - {{additional skill}}
---

{{instructions of the base role, copied from .engineering/agents/{{base-role}}.json}}

Specialisation:
{{what this specialist checks, in this workspace's own terms}}
Gates: {{gate ids, as in profile.json}}
Evidence: {{source paths that show the specialist is needed, as in profile.json}}

Assigned skills: {{skills of the base role}}, {{additional skill}}
Permission intent: {{permissionIntent of the base role}}. Enforce through native runtime configuration; do not expand your scope.
Read .engineering/constitution.md and the current feature context.
