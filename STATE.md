# Current state

General distributes a current-state template and a module index. The source gate checks exact path coverage, tree freshness, state changes and prompt budgets. Optional consumer CI targets main. Related work shares a PR.

## Verification

Six local tests cover installation, upgrades, state, stale snapshots, workflow generation, removed modules and the source gate. Remote enforcement requires an active ruleset. No model-quality gain or Actions savings measured.

## Next

Verify required checks on GitHub and compare paired tasks using RESEARCH.md.
