"""Install General into a local repository. Python 3.9+."""
import argparse
from pathlib import Path

source = Path(__file__).resolve().parent / "general"
parser = argparse.ArgumentParser()
parser.add_argument("repo", type=Path)
parser.add_argument("--upgrade", action="store_true")
parser.add_argument("--ci", action="store_true", help="Add a new General workflow for main")
args = parser.parse_args()
root = args.repo.resolve()
if not (root / ".git").exists():
    parser.error("Pass a Git repository root")
if args.ci and (root / ".github/workflows/general.yml").exists():
    parser.error("Review existing workflow manually")
dest = root / ".harness"
agent = root / "AGENTS.md"
managed = ["engineering.md", "security.md", "check.py"]
if dest.is_symlink() or agent.is_symlink():
    parser.error("Refusing symlink destinations")
if args.upgrade:
    if not (dest / "STATE.md").is_file() or not all((dest / f).is_file() for f in managed):
        parser.error("Missing General installation")
elif dest.exists():
    parser.error("Existing .harness directory. Inspect before upgrading.")
managed.append("index.py")
payload = {f: (source / f).read_bytes() for f in managed + ["STATE.md", "AGENTS.md"]}
dest.mkdir(exist_ok=True)
for name in managed:
    target = dest / name
    if target.is_symlink() or (target.exists() and target.stat().st_nlink > 1):
        parser.error("Unsafe target " + name)
for name in managed:
    (dest / name).write_bytes(payload[name])
if not args.upgrade:
    (dest / "STATE.md").write_bytes(payload["STATE.md"])
    if agent.exists():
        print("Existing AGENTS.md preserved. Merge general/AGENTS.md manually.")
    else:
        agent.write_bytes(payload["AGENTS.md"])
print("Review AGENTS.md, fill .harness/STATE.md and run python .harness/check.py")

if args.ci:
    workflow = root / ".github/workflows/general.yml"
    if any(p.is_symlink() for p in [root / ".github", workflow.parent, workflow]):
        parser.error("Unsafe workflow path")
    workflow.parent.mkdir(parents=True, exist_ok=True)
    template = (source.parent / ".github/workflows/general.yml").read_text(encoding="utf8")
    template = template.split("      - run: python3 gate.py")[0] + """      - run: python3 .harness/check.py
      - run: python3 .harness/index.py --check
      - name: Require a memory update relative to main
        run: |
          git show HEAD^1:.harness/STATE.md > "$RUNNER_TEMP/previous" || {
            git cat-file -e HEAD^1
            echo 'First installation'
            exit 0
          }
          python3 -c 'import sys,pathlib as p,os
          old = (p.Path(os.environ["RUNNER_TEMP"]) / "previous").read_bytes()
          sys.exit(old.split() == p.Path(".harness/STATE.md").read_bytes().split())'
"""
    with workflow.open("x", encoding="utf8") as stream:
        stream.write(template)
