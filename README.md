# GrayMoon.Engineering

A self-specialising foundation for specification-driven autonomous multi-repository engineering.

Maintainer: Matt Janda (Matt.janda.Kingston@gmail.com).

## Getting started

1. Add this repository to your target workspace as a reference checkout. Exclude it from product delivery.
2. Open the workspace root in Claude Code or Cursor. Enable GrayMoon MCP and, where available, CodeGraph.
3. Ask: **Execute `GrayMoon.Engineering/BOOTSTRAP.md`.**
4. Review the profile, documentation audit, exact digest, model assignments and permissions before provisioning.
5. Start a fresh client session. Invoke `/gm-develop`, `/gm-status`, `/gm-batch`, `/gm-resume`, `/gm-refresh` or `/gm-deliver` where available, or ask the agent to follow the delivered workflow.

The installed profile is self-contained; the foundation checkout can be removed. GrayMoon MCP, optional CodeGraph, the chosen AI client and Python 3.10+ (deterministic utility) remain external prerequisites. Workflows are agent-guided, not a custom runtime or scheduler.

## Layout

- base: constitution, agents, skills, workflows and policies
- catalogue: pinned upstream references, not bundled third-party plugins
- bootstrap: discovery, specialisation and provisioning
- providers: native client projections and limitations
- schemas, templates, evaluations: portable contracts and verification scenarios
- tools: inventory, profile, provisioning and state validation

Run `python tools/engineering.py validate-foundation` and `python -m unittest discover -s tests -v`.

The utility verifies structure, digests and recorded evidence, not the authenticity of human approvals, external CI results or runtime tool permissions. Validate against real clients and MCP using docs/acceptance.md before enabling unattended delivery.

REFRESH.md maintains knowledge without the foundation. UPDATE.md defines reviewed upstream reconciliation; v0.1 does not automatically merge upstream changes.
