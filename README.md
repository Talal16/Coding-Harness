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

## Batch CI

Use one branch per related outcome. Run local tests for each edit. Push the batch once and open a ready PR or promote a draft. Draft jobs are skipped. New ready pushes rerun one Linux job and cancel superseded work on that PR. Different PRs remain independent. No push or scheduled trigger. Do not combine unrelated changes. [Events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) and [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).

The source gate checks the merged tree against its first parent. Refresh with python gate.py --refresh after staging edits and updating index links. Stage INDEX.md. Run python gate.py origin/main and python -m unittest -v.

For consumers use python harness.py ../my-project --ci on installation or add --upgrade --ci for existing installations without a General workflow. Target main. Keep app tests as separate required checks. Consumer checks validate paths, state changes and the staged snapshot. Run on a clean tree. Existing workflows are never replaced.

After the workflow is present, an authenticated admin can create the additive rule once from this checkout:

    gh api --method POST repos/Talal16/Coding-Harness/rulesets --input ruleset.json
    gh api repos/Talal16/Coding-Harness/rules/branches/main

Check for an existing rule first. Require General gate from GitHub Actions, up-to-date branches and PRs with no bypass. Private repos need an eligible plan. Verify with a failing test PR. Keep admin credentials away from agents and independently review workflow and validator changes. A changed state can still be inaccurate. See [protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
