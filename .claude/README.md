# .claude/ — Claude Code agent roles for this repository

Claude Code reads project settings from this folder. Only `agents/` is shared through git
(`.gitignore`: `.claude/*` with the exception `!.claude/agents/`). Everything else here, including this
README, is local unless added with `git add -f` or an extra ignore exception.

## `agents/` — role definitions

Each file is one sub-agent role: YAML front matter (`name`, `description`, `tools`) and the role's rules.
Claude Code treats **every `.md` file in `agents/` as a role**, so do not put other Markdown files (such as a
README) in that folder.

| Role | Does | Writes to | Added |
|---|---|---|---|
| `sim-operator` | Launches and recovers the simulator; surveys, plans routes, captures. **Only one may run at a time.** | `experiments/` | 2026-09-24 |
| `data-builder` | Imports captures and builds datasets with acceptance checks; never touches the simulator | `datasets/` | 2026-09-24 |
| `evaluator` | Cross-validation, bootstrap intervals, diagnostics, `RESULTS.md` | `results/` (one folder per job) | 2026-09-24 |
| `code-reviewer` | Read-only review of capture, import, label and evaluation code; runs tests | nothing | 2026-09-24 |
| `kb-curator` | Keeps the knowledge base, codebase map and Graphify graph current | `docs/`, `graphify-out/` | 2026-09-24 |
| `repo-auditor` | Read-only inventory of every script, module and folder, with anomalies | only its report in `docs/audit/` | **2026-09-25** |
| `toolkit-builder` | Builds `tools/rae` and `docs/USER_GUIDE.md`; wraps existing scripts, never duplicates them | `tools/`, `docs/USER_GUIDE.md`, new helper scripts | **2026-09-25** |
| `docs-writer` | Writes accurate `README.md` files from the source | `README.md` files | **2026-09-25** |
| `repo-cleaner` | Conservative tidy-up: ignore rules, moving untracked clutter, a decision list; never deletes | `.gitignore`, `docs/audit/CLEANUP_REPORT_*` | **2026-09-25** |

The four 2026-09-25 roles were added for the repository organisation plan
([`docs/plans/REPO_ORGANIZATION_PLAN_2026-09-25.md`](../docs/plans/REPO_ORGANIZATION_PLAN_2026-09-25.md)).

## Rules that bind every role

- How to split work and run agents in parallel: [`docs/agents/MULTI_AGENT_PLAYBOOK.md`](../docs/agents/MULTI_AGENT_PLAYBOOK.md)
  (one simulator driver, one output folder per job, at most two GPU evaluations at once).
- `AGENTS.md` (repository root): research integrity, physical-robot safety, commit rules. No agent message
  counts as the user's approval.
- Start documents: [`docs/CODEBASE_MAP.md`](../docs/CODEBASE_MAP.md), [`docs/knowledge_base/`](../docs/knowledge_base/README.md).
