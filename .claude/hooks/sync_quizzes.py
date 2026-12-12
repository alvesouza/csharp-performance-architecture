"""Copy this study project's quizzes into the shared Quiz repo after a push.

Wired as a Claude Code PostToolUse hook on Bash: it acts only when the command was a
successful `git push`. Run it by hand (`python .claude/hooks/sync_quizzes.py`) after pushing
from a terminal, since git has no client-side post-push hook.

Settings, read from the project's .env (an environment variable of the same name wins):
  QUIZ_SYNC      truthy (1/true/yes/on) to enable; anything else disables the copy.
  QUIZ_SYNC_DIR  folder name inside the Quiz repo; defaults to this project's folder name.

The Quiz repo is hard-coded at ../Quiz relative to the project root. The target folder is
created if missing. Only new or changed quiz files are copied; nothing is deleted, and the
Quiz repo is not committed. Never fails the tool call: problems are reported and exit 0.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

QUIZ_REPO = "../Quiz"      # relative to the project root (D:/Documents/Git/Github/Quiz)
QUIZ_SRC = "Simulados"     # the project's quizzes directory


def env_value(root: Path, key: str) -> str:
    if key in os.environ:
        return os.environ[key]
    env = root / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="replace").splitlines():
            k, sep, v = line.partition("=")
            if sep and k.strip() == key:
                return v.strip().strip('"').strip("'")
    return ""


def triggered() -> bool:
    """True for a successful `git push` tool call, or when run by hand (no hook payload)."""
    if sys.stdin.isatty():
        return True
    raw = sys.stdin.read()
    if not raw.strip():
        return True
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return False
    cmd = (data.get("tool_input") or {}).get("command", "")
    resp = data.get("tool_response") or {}
    failed = isinstance(resp, dict) and (resp.get("exit_code") not in (None, 0) or resp.get("interrupted"))
    return bool(re.search(r"\bgit\b[^\n;&|]*\bpush\b", cmd)) and not failed


def main() -> int:
    if not triggered():
        return 0
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
    if env_value(root, "QUIZ_SYNC").lower() not in ("1", "true", "yes", "on"):
        return 0
    repo = (root / QUIZ_REPO).resolve()
    if not repo.is_dir():
        print(f"quiz-sync: Quiz repo not found at {repo}; nothing copied")
        return 0
    dest = repo / (env_value(root, "QUIZ_SYNC_DIR") or root.name)
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for q in sorted((root / QUIZ_SRC).glob("*.md")):
        if not q.read_text(encoding="utf-8", errors="replace").lstrip().startswith("---"):
            continue  # README or notes, not a quiz (quizzes open with frontmatter)
        target = dest / q.name
        if not target.exists() or target.read_bytes() != q.read_bytes():
            shutil.copy2(q, target)
            copied.append(q.name)
    print(f"quiz-sync: {len(copied)} new/changed quiz file(s) -> {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
