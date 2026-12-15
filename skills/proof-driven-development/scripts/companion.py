#!/usr/bin/env python3
"""Print the path of a companion skill's SKILL.md, fetching it if needed.

Uses addyosmani/agent-skills at the one reviewed commit below, fetched once
into a cache. Only if that fails, as offline, does it fall back to a skill
folder, with a warning, since a local copy may be another author's. --fetch
forbids that fallback. Nothing
from the repository is installed or run. Exit codes: 0 found, 1 not available,
2 bad usage.
"""

import os
import re
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

REPOSITORY = "https://github.com/addyosmani/agent-skills.git"
# Reviewed 2026-12-15. Read the changes before moving this.
COMMIT = "57d90c8b288b6d87787e6451f24af6e095ef4488"
FOLDERS = (".claude/skills", ".agents/skills", ".codex/skills")
PLUGIN = ".gemini/config/plugins/agent-skills/skills"  # Antigravity


def installed(name):
    bases = []
    for folder in (Path.cwd(), *Path.cwd().parents):
        bases.append(folder)
        if (folder / ".git").exists():
            break
    else:
        bases = [Path.cwd()]
    places = [base / folder for base in (*bases, Path.home()) for folder in FOLDERS]
    for place in (*places, Path.home() / PLUGIN):
        file = place / name / "SKILL.md"
        if file.is_file():
            text = file.read_text(encoding="utf-8", errors="replace")
            if re.search(rf"^name: *{name} *$", text, re.MULTILINE):
                return file
    return None


def git(folder, *args):
    # GIT_DIR and its kin outrank -C, and would aim git at the user's repository.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(
        ["git", "-C", str(folder), *args],
        check=True,
        stdout=subprocess.DEVNULL,
        env=env,
    )


def checkout():
    """Return the cached checkout of the commit, fetching it the first time."""
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    folder = cache / "proof-driven-development" / COMMIT
    if (folder / ".git" / "fetched").is_file():
        return folder
    print(f"Fetching {REPOSITORY} at {COMMIT}", file=sys.stderr)
    folder.parent.mkdir(parents=True, exist_ok=True)
    # Build in a private folder, then move it into place, so parallel runs
    # never share a half-made checkout.
    work = Path(tempfile.mkdtemp(prefix=".fetch-", dir=folder.parent))
    try:
        git(work, "init", "--quiet")
        git(work, "fetch", "--quiet", "--depth", "1", REPOSITORY, COMMIT)
        git(work, "checkout", "--quiet", "--force", COMMIT)
        (work / ".git" / "fetched").touch()
        if folder.exists() and not (folder / ".git" / "fetched").is_file():
            shutil.rmtree(folder, ignore_errors=True)  # Left by an older version.
        try:
            work.rename(folder)
        except OSError:
            if not (folder / ".git" / "fetched").is_file():
                raise  # Another run did not finish it either.
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return folder


def main(argv=None):
    names = sys.argv[1:] if argv is None else list(argv)
    fetch = "--fetch" in names
    names = [name for name in names if name != "--fetch"]
    if len(names) != 1 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", names[0]):
        print("usage: companion.py [--fetch] SKILL-NAME", file=sys.stderr)
        return 2
    try:
        file = checkout() / "skills" / names[0] / "SKILL.md"
    except (OSError, subprocess.CalledProcessError) as error:
        file = None if fetch else installed(names[0])
        if file is None:
            print(f"error: could not fetch {names[0]}: {error}", file=sys.stderr)
            return 1
        print(
            f"warning: offline, using a local copy of unknown origin: {file}",
            file=sys.stderr,
        )
    if not file.is_file():
        print(f"error: {REPOSITORY} has no skill named {names[0]}", file=sys.stderr)
        return 1
    print(file)
    return 0


if __name__ == "__main__":
    sys.exit(main())
