"""Validate the current-state contract without executing repository commands."""
import re
from pathlib import Path

root = Path(__file__).resolve().parent
state = (root / "STATE.md").read_text(encoding="utf-8")
if len(state.encode()) > 4096:
    raise SystemExit("STATE exceeds 4096 UTF-8 bytes. Move details to linked docs.")
parts = re.split(r"^# (.+)$", state, flags=re.M)
if parts[0].strip() or parts[1::2] != ["Goal", "Constraints", "Sources", "Verification", "Next"]:
    raise SystemExit("Restore the five template headings in order.")
for title, body in zip(parts[1::2], parts[2::2]):
    if not body.strip() or "TODO" in body:
        raise SystemExit("Complete " + title)
for line in parts[6].strip().splitlines():
    path = (root.parent / line.strip()).resolve()
    if not line.strip() or Path(line.strip()).is_absolute() or root.parent not in path.parents or not path.is_file():
        raise SystemExit("Expected an existing relative file path: " + line)
print("State structure and paths OK. Verify factual accuracy separately.")
