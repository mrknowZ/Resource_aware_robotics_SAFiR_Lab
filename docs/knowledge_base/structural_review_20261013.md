# Structural review — 2026-10-13

What happened: a review found environment-role ambiguity, experiment-script coupling,
fragmented test entry points, CLI growth and documentation drift. Disk currently has
22G available at 99% use, rather than the prior handoff's 2.2G.

Why: workstation-specific configuration and incremental experiment additions have
outgrown the original simulator-focused navigation and CLI organization.

How found: static source review, tracked-file inventory, `df -h .`, and Graphify
freshness check (CURRENT, 292 sources). Detailed evidence and acceptance gates:
[structural review](../audit/STRUCTURAL_REVIEW_2026-10-13.md).

Fix status: the root fixture command moved to `scripts/fixtures/`; a project
structure guide and navigation links now state ownership and output locations.
The larger coupling, environment and test-command recommendations remain open.
The moved fixture command was run in a temporary directory and its dataset
reported `domain: fixture`.
Do not infer that deleting old code fixes its previous failing tests, or that a passing
subset covers the entire repository. Do not delete a demo on a stale import claim alone.
