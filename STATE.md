# Current state

General supports installation and upgrades for Git repositories using Python 3.9+. The source repository uses INDEX.md and this snapshot. Consumer repositories use .harness/STATE.md and generated .harness/index JSON. Keep current facts only.

Three local unittest cases cover installation, upgrade preservation, state validation, module discovery and stale snapshots. Semantic accuracy requires review. CI enforcement and token savings remain unverified.

Next priority is a controlled pilot on a representative repository using RESEARCH.md.
