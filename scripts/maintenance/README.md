# Repository maintenance

`source_index.py` reads first-party source and builds the folder-by-folder index without importing it. Run `rae structure --write`, then `rae structure --check`. Output: `docs/audit/SOURCE_INDEX.md`. It does not move or delete source/data. Graphify and record indexing retain their established entry points: `scripts/build_knowledge_graph.py` and `rae index`.
