"""Install General into a local repository. Python 3.9+."""
import argparse
from pathlib import Path

source = Path(__file__).resolve().parent / "general"
parser = argparse.ArgumentParser()
parser.add_argument("repo", type=Path)
parser.add_argument("--upgrade", action="store_true")
args = parser.parse_args()
root = args.repo.resolve()
if not (root / ".git").exists():
    parser.error("Pass a Git repository root")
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
