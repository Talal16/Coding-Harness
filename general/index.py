"""Build a shared, replaceable index from Git's tracked paths."""
import argparse
import json
import hashlib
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
out = repo / ".harness/index"
if out.parent.is_symlink():
    parser.error("Unsafe harness directory")
spec = ["--", ".", ":(exclude).harness/index/**"]
if subprocess.run(["git", "-C", repo, "diff", "--quiet", *spec]).returncode:
    parser.error("Review and stage intended changes before refreshing or checking")
entries = git("ls-files", "--stage", "-z", *spec)
paths = sorted({row.split(b"\t", 1)[1].decode() for row in entries.split(b"\0") if row})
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
files["snapshot.json"] = {"reviewed_tree": hashlib.sha256(entries).hexdigest()}
if out.is_symlink():
    parser.error("Unsafe index directory")
if not args.check:
    out.mkdir(parents=True, exist_ok=True)
for old in out.glob("module-*.json"):
    if old.stem[7:].isdigit() and old.name not in files:
        if args.check:
            raise SystemExit("Obsolete module index")
        old.unlink()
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
