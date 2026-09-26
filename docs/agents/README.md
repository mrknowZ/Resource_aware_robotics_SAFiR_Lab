# docs/agents/ — working with several AI agents

How to split work across several AI agents (Claude Code sub-agents) without them breaking each other's
runs.

| File | What it is |
|---|---|
| [`MULTI_AGENT_PLAYBOOK.md`](MULTI_AGENT_PLAYBOOK.md) | Roster of roles, what each writes, hard rules for parallel work (one simulator driver; one output folder per job; at most two GPU evaluations at once; every agent reports its output folder and logs fixes in the knowledge base), typical parallel patterns |

The role definitions themselves are in `.claude/agents/*.md` (see [`.claude/README.md`](../../.claude/README.md)).
The playbook's roster lists the five roles of 2026-09-24; four more were added on 2026-09-25 for the
repository organisation (repo-auditor, toolkit-builder, docs-writer, repo-cleaner;
[`../plans/REPO_ORGANIZATION_PLAN_2026-09-25.md`](../plans/REPO_ORGANIZATION_PLAN_2026-09-25.md)).

`AGENTS.md` at the repository root binds every agent (research integrity, physical-robot safety, commits).

Related: [`../CODEBASE_MAP.md`](../CODEBASE_MAP.md) · [`../README.md`](../README.md)
