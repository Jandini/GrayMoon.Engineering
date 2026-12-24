---
name: gm-workspace-discovery
description: "Establish GrayMoon workspace and feature identity, repository coverage and revision baselines."
user-invocable: false
---

# Establish GrayMoon workspace and feature identity, repository coverage and revision baselines.

**Owns:** inventory/coverage. Read the approved constitution and task scope. Other skills own their distinct outputs; do not repeat their work.

Resolve the active context from installed GrayMoon MCP; cross-check graymoon.json and the actual checkout root for each independent repository. A .git directory or linked-worktree .git file identifies a candidate checkout; verify the Git top-level matches that repository. Do not require .gitmodules, discover repositories from submodule metadata, or infer product repositories from arbitrary nested folders. Record repository URL/identity, reference/read-only flags, HEAD and dirty state, dependency levels, unavailable checkouts and context identity. Never use the main checkout for a feature. The foundation's source repository is listed and treated like any other when it is a repository of the workspace; exclude only a temporary foundation checkout used for an update, even if the index contains it. Take repositories, revisions and flags from gm_workspace_status; project files read from disk are a starting point, not proof of effective project settings. If MCP is unavailable, perform read-only filesystem/Git inspection and mark mutation capability blocked. Return the baseline and coverage gaps; delegate symbol relationships to gm-code-intelligence and architectural interpretation to gm-architecture.

Return the owned output, evidence references, limitations and next action. If scope or authority is missing, report blocked.
