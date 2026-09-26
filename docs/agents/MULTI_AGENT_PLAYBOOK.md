# Multi-agent playbook

How to split work across several AI agents at once without them breaking each
other. Role definitions: `.claude/agents/*.md` (Claude Code subagents).

## Roster

| Agent | Does | Writes to | Parallel? |
|---|---|---|---|
| `sim-operator` | launch/recover sim, survey, plan routes, capture | `experiments/` | **Exclusive** — one at a time |
| `data-builder` | import captures, build datasets, acceptance checks | `datasets/` | yes, one dataset each |
| `evaluator` | cross-validation, intervals, diagnostics, `RESULTS.md` | `results/` | yes, one output folder each |
| `code-reviewer` | read-only review + tests | nothing | yes |
| `kb-curator` | knowledge base, codebase map, Graphify | `docs/`, `graphify-out/` | yes, once per session end |
| `repo-auditor` | read-only inventory of scripts/folders + anomaly list | `docs/audit/` | yes |
| `toolkit-builder` | `tools/rae` user command, `docs/USER_GUIDE.md`, new helper scripts | `tools/`, new `scripts/` files | yes, one at a time |
| `docs-writer` | accurate README.md per folder (reads source first) | `README.md` files | yes, on disjoint folders |
| `repo-cleaner` | `.gitignore`, moving untracked clutter, decision list — never deletes | `.gitignore`, `docs/audit/` | one at a time |

## Hard rules for parallel work

1. **One simulator driver.** A second RPC client moving vehicles corrupts runs.
   Read-only queries are fine only when the sim-operator is idle.
2. **One output folder per job.** Two evaluations sharing a folder once deleted
   folds mid-write and produced a plausible wrong result.
3. **GPU is shared:** at most two evaluations at once on this machine.
4. **Every agent reports its output folder** and logs new problems/fixes in
   `docs/knowledge_base/`.
5. **Integrity rules in `AGENTS.md` bind every agent.**

## Typical parallel patterns

**While capturing:** `sim-operator` runs a session; meanwhile `data-builder`
builds the previous session's dataset and `code-reviewer` reviews the latest
code change.

**After a dataset is built:** two `evaluator`s in parallel — one leave-one-run-out,
one leave-one-area-out — into separate `results/` folders.

**End of session:** `kb-curator` merges what everyone found into the knowledge
base and rebuilds Graphify.

## Hand-offs

| From → to | What is handed over |
|---|---|
| sim-operator → data-builder | list of passing capture folders, their settings snapshot, exclusions |
| data-builder → evaluator | `datasets/<name>/dataset/dataset.json`, `acceptance.json`, area map |
| evaluator → user | `results/<name>/RESULTS.md` path and verdict |
| anyone → kb-curator | problems met, causes, fixes, evidence paths |

## Example requests

- "Use the evaluator agent to run leave-one-area-out on datasets/X into results/X_by_area."
- "Run the code-reviewer agent on the changes to scripts/run_route_session.py."
- "In parallel: data-builder on the round-3 captures, and evaluator on round 2 with the oracle diagnostic."

## Example: repository organisation (2026-09-25)
Wave 1: `repo-auditor` + `toolkit-builder` + `docs-writer` (data folders) in parallel on disjoint paths;
wave 2: `docs-writer` (code folders, using the audit) + `repo-cleaner`; wave 3: `code-reviewer`; the main
session restored anything an agent changed by accident, integrated and committed. Lesson: give every agent an
explicit write-scope, and forbid overwriting tracked records (a test run rewrote a cited `check.json`).
