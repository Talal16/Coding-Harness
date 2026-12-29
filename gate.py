"""Validate a merged PR against its first parent, or refresh the staged source index."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args])


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def changed(base, path):
    previous = git("show", f"{base}:{path}").decode()
    current = Path(path).read_text(encoding="utf8")
    require(previous.split() != current.split(), f"Refresh {path} for this batch")


def main(arg):
    index = Path("INDEX.md")
    body = index.read_text(encoding="utf8").split("\nReviewed tree:")[0].rstrip()
    tracked = set(git("ls-files", "-z").decode().split("\0")) - {""}
    links = re.findall(r"\]\(([^)]+)\)", body)
    require(sorted(links) == sorted(tracked), f"Fix missing, duplicate or stale links: {tracked ^ set(links)}")
    require(not git("diff", "--name-only", "--", ".", ":(exclude)INDEX.md"), "Stage reviewed changes")
    entries = git("ls-files", "--stage", "-z", "--", ".", ":(exclude)INDEX.md")
    expected = body + "\n\nReviewed tree: " + hashlib.sha256(entries).hexdigest() + "\n"
    if arg == "--refresh":
        index.write_text(expected, encoding="utf8")
        return
    require(index.read_text(encoding="utf8") == expected, "Stale INDEX.md")
    changed(arg, "STATE.md")
    changed(arg, "INDEX.md")
    for name, limit in [("AGENTS.md", 1500), ("general/AGENTS.md", 1500), ("STATE.md", 4096)]:
        require(0 < Path(name).stat().st_size <= limit, f"Check context budget for {name}")
    state = Path("STATE.md").read_text(encoding="utf8")
    for heading in ("# Current state", "## Verification", "## Next"):
        require(heading + "\n\n" in state and state.split(heading + "\n\n")[1].split("\n#")[0].strip(), heading)


if __name__ == "__main__":
    main(sys.argv[1])
