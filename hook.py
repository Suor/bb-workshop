"""SessionStart hook for Codex and agy: puts the map and the user's rules into their context.

Started in a mod's own repo they don't see the AGENTS.md above it either, it's added.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
data = json.load(sys.stdin)
is_agy = "workspacePaths" in data
cwd = Path(data["workspacePaths"][0] if is_agy else data["cwd"]).resolve()

if cwd == ROOT or ROOT in cwd.parents:
    names = ("AGENTS.md", "MAP.md", "AGENTS.local.md")[cwd == ROOT:]
    paths = [ROOT / name for name in names if (ROOT / name).exists()]
    text = "\n\n".join(f"# Instructions from {p}\n\n{p.read_text(encoding='utf-8')}" for p in paths)
    print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": text}}]} if is_agy else {
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))
