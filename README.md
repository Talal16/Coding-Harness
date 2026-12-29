# Coding Harness · General

A portable project memory, module map and review contract for coding agents. [File index](INDEX.md) · [Current state](STATE.md) · [Research](RESEARCH.md)

## Adopt in a Git repository

Use Python 3.9+ and Git. From this checkout run:

    python harness.py ../my-project
    cd ../my-project

Review the generated files. If AGENTS.md already exists, merge the General instructions manually. For agents with another entry point, direct them to read AGENTS.md. Fill .harness/STATE.md with current facts. Put one repository-relative file path per line under Sources, without bullets. Verification should identify the command, result and remaining uncertainty.

    python .harness/check.py
    git add -- AGENTS.md .harness
    python .harness/index.py
    git add -- .harness/index
    python .harness/index.py --check

Review before staging and include only intended paths. Run both checks in CI on a clean checkout before builds. Require them in branch settings for enforcement. These commands do not configure CI or branch protection.

## Maintenance

Use python harness.py ../my-project --upgrade from a reviewed revision. This replaces the managed scripts and guides. Preserve project customizations in AGENTS.md and STATE.md. Compare updated general/AGENTS.md manually on upgrades.

The index groups staged Git paths by nearest nested package manifest, falling back to top-level folders and root files. It excludes its own generated directory and untracked files. The snapshot fingerprints staged paths, modes and object IDs including memory. Review untracked files separately. Use a clean worktree for concurrent tasks. Refresh after merges. Never refresh blindly to silence a failure.

Run python -m unittest -v here to test the installer and checks.
