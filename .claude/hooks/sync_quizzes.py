"""Copy this study project's quizzes into the shared Quiz repo before each push.

Run by the git pre-push hook `.githooks/pre-push` (enabled with
`git config core.hooksPath .githooks`); git has no client-side post-push hook. It can also be
run by hand: `python .claude/hooks/sync_quizzes.py`.

Settings, read from the project's .env (an environment variable of the same name wins):
  QUIZ_SYNC      truthy (1/true/yes/on) to enable; anything else disables the copy.
  QUIZ_SYNC_DIR  folder name inside the Quiz repo; defaults to this project's folder name.

The Quiz repo is hard-coded at ../Quiz relative to the project root. The target folder is
created if missing. Only new or changed quiz files are copied; nothing is deleted. Then the
course folder alone (pathspec) is committed and the Quiz repo pushed, so other pending changes
there are never swept in. Never blocks the push: problems are reported and it exits 0.
"""
import os
import shutil
import subprocess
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


def main() -> int:
    root = Path(__file__).resolve().parents[2]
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
    commit_and_push(repo, dest, root.name)
    return 0


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def commit_and_push(repo: Path, dest: Path, project: str) -> None:
    """Commit only `dest` (anything uncommitted there, including earlier copies) and push."""
    rel = dest.relative_to(repo).as_posix()
    if not git(repo, "status", "--porcelain", "--", rel).stdout.strip():
        return
    git(repo, "add", "--", rel)
    c = git(repo, "commit", "-q", "-m", f"Sync quizzes from {project}", "--", rel)
    if c.returncode:
        print(f"quiz-sync: commit in {repo} failed: {(c.stderr or c.stdout).strip()}")
        return
    p = git(repo, "push", "-q")
    print("quiz-sync: Quiz repo pushed" if p.returncode == 0
          else f"quiz-sync: committed, but push of {repo} failed: {p.stderr.strip()}")


if __name__ == "__main__":
    sys.exit(main())
