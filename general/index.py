"""Build a local, disposable index from Git's tracked paths."""
import argparse
import json
import subprocess
from pathlib import Path

markers = {"pom.xml", "build.gradle", "build.gradle.kts", "pyproject.toml",
           "package.json", "go.mod", "Cargo.toml", "setup.py", "composer.json"}
parser = argparse.ArgumentParser()
parser.add_argument("repo", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
repo = args.repo.resolve()


def git(*cmd):
    return subprocess.check_output(["git", "-C", repo, *cmd])


if git("rev-parse", "--show-prefix").strip():
    parser.error("Use the repository root")
out = Path(git("rev-parse", "--absolute-git-dir").decode().rstrip("\n")) / "harness-index"
paths = sorted(set(git("ls-files", "-z").decode().split("\0")) - {""})
roots = {p.rpartition("/")[0] for p in paths if p.rpartition("/")[2] in markers}
groups = {}
for path in paths:
    pieces = path.split("/")
    parent = path.rpartition("/")[0]
    while parent and parent not in roots:
        parent = parent.rpartition("/")[0]
    module = parent or (pieces[0] if len(pieces) > 1 else ".")
    groups.setdefault(module, []).append(path)

summary = {}
files = {}
for i, module in enumerate(sorted(groups)):
    name = f"module-{i}.json"
    summary[module] = {"count": len(groups[module]), "index": name}
    files[name] = groups[module]
files["modules.json"] = summary
if out.is_symlink():
    parser.error("Unsafe index directory")
if not args.check:
    out.mkdir(exist_ok=True)
for name, value in files.items():
    target = out / name
    data = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    if target.is_symlink() or (target.exists() and target.stat().st_nlink > 1):
        parser.error("Unsafe index file")
    if args.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != data:
            raise SystemExit("Index stale. Rebuild without --check.")
    else:
        target.write_text(data, encoding="utf-8")
print(len(paths), "tracked paths in", len(groups), "groups:", out / "modules.json")
