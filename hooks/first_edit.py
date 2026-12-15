#!/usr/bin/env python3
"""Hold an agent's first file edit in a repository that adopted the method.

Runs before an edit tool in Claude Code, Codex and Antigravity. A repository
opts in by naming the skill in AGENTS.md, CLAUDE.md or .claude/CLAUDE.md.
There, each agent's first edit in a repository is denied, with a reason that
names the skill. Claude Code reports when the skill loads, so there edits stay
held until it loads, at most MAX_HOLDS times. Elsewhere one hold is all. Any
doubt or fault lets the edit through: this is a reminder, and Git hooks and CI
are the gates.
"""

import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

SKILL = "proof-driven-development"
GUIDES = ("AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md")
PATCH_FILE = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", re.MULTILINE)
CLAUDE_EDITS = {"Write", "Edit", "NotebookEdit"}  # Claude Code reports skill loads
MAX_HOLDS = 3  # Claude Code only. A setup that never records a load still works.
REPEAT = (
    f"This repository follows {SKILL} ({{guide}}). Edits are held until the skill "
    f"is loaded. Load the {SKILL} skill now and follow 'Work on a change'; for "
    "a comment or typo it says to just make the edit. Then edit again."
)
REASON = (
    f"This repository follows {SKILL} ({{guide}}), and this is the first edit "
    "of the session, so it was held once. If the skill is already loaded, or "
    "the edit cannot affect behavior, such as a comment or a typo, make it "
    f"again now. Otherwise load the {SKILL} skill first and follow 'Work on a "
    "change'. Later edits are not held."
)


def edited_paths(event):
    """Return the files the tool call would change, as absolute paths."""
    call = event.get("toolCall") or {}
    arguments = event.get("tool_input") or call.get("args") or {}
    keys = ("file_path", "notebook_path", "Path", "TargetFile", "AbsolutePath")
    named = [arguments.get(key) for key in keys]
    named += PATCH_FILE.findall(str(arguments.get("command", "")))
    folder = Path(event.get("cwd") or os.getcwd())
    return [folder / name.strip() for name in named if name]


def adopted(path):
    """Return the (repository, guide) that opts in above a path, or None."""
    guide = None
    for folder in path.resolve().parents:
        for name in GUIDES:
            file = folder / name
            if (
                guide is None
                and file.is_file()
                and SKILL in file.read_text(encoding="utf-8", errors="replace")
            ):
                guide = file
        if (folder / ".git").exists():
            return (folder, guide) if guide else None
    return None


def state_file(*key):
    user = os.getuid() if hasattr(os, "getuid") else os.environ.get("USERNAME", "")
    folder = Path(tempfile.gettempdir()) / f"{SKILL}-hook-{user}"
    folder.mkdir(mode=0o700, exist_ok=True)
    return folder / hashlib.sha256("\0".join(map(str, key)).encode()).hexdigest()


def first_time(*key):
    """Record the key. Return True only the first time it is seen."""
    try:
        state_file(*key).touch(exist_ok=False)
    except FileExistsError:
        return False
    return True


def hold(event):
    """Return the reason to hold this edit, or None to let it through."""
    session = event.get("session_id") or event.get("conversationId")
    if not session:
        return None
    agent = event.get("agent_id") or ""
    loaded = (event.get("tool_input") or {}).get("skill")
    prompt = str(event.get("prompt") or "").lstrip()
    if prompt.startswith("/"):  # A slash command loads the skill without the tool.
        loaded = prompt.split()[0][1:]
    if loaded or event.get("hook_event_name") == "UserPromptSubmit":
        if loaded.split(":")[-1] == SKILL:
            first_time(session, agent, "loaded")
        return None
    if not first_time(session, agent, "loaded"):
        return None  # The skill was loaded in this session.
    # Undo the mark: it records a load, and none happened.
    marker = state_file(session, agent, "loaded")
    marker.unlink(missing_ok=True)
    repeat = event.get("tool_name") in CLAUDE_EDITS
    for path in edited_paths(event):
        found = adopted(path)
        if found:
            repository, guide = found
            guide = guide.relative_to(repository)
            for hold in range(MAX_HOLDS if repeat else 1):
                if first_time(session, agent, repository, hold):
                    return (REPEAT if repeat else REASON).format(guide=guide)
            return None
    return None


def main():
    event = json.load(sys.stdin)
    reason = hold(event)
    if "toolCall" in event:  # Antigravity
        print(json.dumps({"decision": "deny", "reason": reason} if reason else {}))
    elif reason:  # Claude Code and Codex
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason,
                    }
                }
            )
        )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # A broken reminder must not stop work.
        print(f"first_edit: {error}", file=sys.stderr)
