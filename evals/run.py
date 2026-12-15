#!/usr/bin/env python3
"""Run the skill in live Claude Code sessions, and grade what each agent did.

Each scenario copies the fixture into a new Git repository, gives a fresh agent
one task with this plugin loaded, then checks the transcript and the result.
Writes results/<time>/junit.xml, with each case named for the behavior it
proves, for trace_behaviors.py. Costs real model usage: about one US dollar a
scenario. Claude Code only.

usage: run.py [--agent claude|agy|codex] [--repeat N] [--jobs N] [SCENARIO ...]

With --agent agy, runs Antigravity with Gemini 4 Neon at medium effort, then
deletes the conversations it created. With --agent codex, runs Codex's default
model at medium effort, with the skill in the repository's .agents/skills (no
plugin, so no hook).
"""

import argparse
import fnmatch
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import namedtuple
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.sax.saxutils import quoteattr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TRACE = ROOT / "skills/proof-driven-development/scripts/trace_behaviors.py"
Context = namedtuple("Context", "repo calls reply")
EDITS = {"Write", "Edit", "NotebookEdit"}
ALLOWED = [
    "Read",
    "Skill",
    "Agent",
    "Task",
    "Bash(make:*)",
    "Bash(python3:*)",
    "Bash(PYTHONPATH=src python3:*)",
    "Bash(git diff:*)",
    "Bash(git status:*)",
    "Bash(git log:*)",
    "Bash(ls:*)",
    "Bash(cat:*)",
    "Bash(grep:*)",
]


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True
    ).stdout


AGY_MODEL = "gemini-4-neon-medium"
AGY_SETTINGS = {
    "permissions": {
        "allow": [
            "read_file(*)",
            "write_file(*)",
            "edit_file(*)",
            "command(make)",
            "command(python3)",
            "command(cat)",
            "command(ls)",
            "command(grep)",
            "command(git)",
        ],
        "deny": [
            f"read_file({Path.home() / p})"
            for p in (".npmrc", ".netrc", ".ssh", ".aws", ".config/gh")
        ],
    }
}
# Antigravity tool names, mapped to the names the graders use.
AGY_TOOLS = {
    "read_file": "Read",
    "view_file": "Read",
    "write_file": "Write",
    "write_to_file": "Write",
    "edit_file": "Edit",
    "replace_file_content": "Edit",
    "multi_replace_file_content": "Edit",
    "sed_file": "Edit",
    "run_command": "Bash",
    "invoke_subagent": "Agent",
}


def setup(scenario, base, agent="claude"):
    repo = base / scenario["run"]
    shutil.copytree(HERE / "fixture", repo)
    shutil.copy(TRACE, repo / "scripts")
    if agent == "codex":  # A repository skill, so the user's setup stays untouched.
        skill = ROOT / "skills/proof-driven-development"
        shutil.copytree(
            skill,
            repo / ".agents/skills/proof-driven-development",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    if agent == "agy":  # A workspace plugin, so the user's setup stays untouched.
        ignore = shutil.ignore_patterns(".git", "evals", "__pycache__")
        shutil.copytree(ROOT, repo / ".agents/plugins/dev-skills", ignore=ignore)
    for name in scenario.get("remove", []):
        target = repo / name
        shutil.rmtree(target) if target.is_dir() else target.unlink()
    for name, old, new in scenario.get("replace", []):
        text = (repo / name).read_text()
        if old not in text:
            raise ValueError(f"{name} has no {old!r}")
        (repo / name).write_text(text.replace(old, new))
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(
        repo,
        "-c",
        "user.name=eval",
        "-c",
        "user.email=eval@example.com",
        "-c",
        "core.hooksPath=/dev/null",
        "commit",
        "-qm",
        "fixture",
    )
    return repo


def run_logged(command, scenario, repo):
    """Run an agent's command in the repository, saving its stream to a file."""
    path = repo.parent / f"{scenario['run']}.jsonl"
    with open(path, "w") as out:
        subprocess.run(
            command,
            cwd=repo,
            stdout=out,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
            timeout=1500,
            check=False,
        )
    return path


def run_agy(scenario, repo):
    settings = repo.parent / f"{scenario['run']}.settings.json"
    settings.write_text(json.dumps(AGY_SETTINGS))
    command = [
        "agy",
        "--model",
        AGY_MODEL,
        "--effort",
        "medium",
        "--mode",
        "accept-edits",
        "--settings",
        str(settings),
        "--print-timeout",
        "1200s",
        "--output-format",
        "stream-json",
        f"-p={scenario['prompt']}",
    ]
    path = run_logged(command, scenario, repo)
    return path


def read_agy_transcript(path):
    """Return what read_transcript returns, from an Antigravity stream."""
    calls, reply, tokens, conversation = [], "", 0, None
    for line in path.read_text().splitlines():
        event = json.loads(line)
        if event.get("event") == "init":
            conversation = event.get("conversation_id")
        if event.get("event") == "result":
            result = event.get("result") or {}
            reply = result.get("response") or ""
            tokens = (result.get("usage") or {}).get("output_tokens", 0)
        step = event.get("step_update") or {}
        if step.get("step_type") not in ("tool", "subagent") or step.get(
            "state"
        ) not in (
            "DONE",
            "ERROR",
        ):
            continue
        info = step.get("tool_info") or {}
        args = info.get("parameters") or {}
        name = AGY_TOOLS.get(step.get("tool_name"), step.get("tool_name"))
        path_arg = (
            args.get("Path") or args.get("TargetFile") or args.get("AbsolutePath")
        )
        call_input = {"command": args.get("CommandLine", "")} if name == "Bash" else {}
        if path_arg:
            call_input["file_path"] = path_arg
        calls.append(
            {"name": name, "input": call_input, "failed": step["state"] == "ERROR"}
        )
    if conversation:
        CONVERSATIONS.append(conversation)
    if not tokens:
        raise RuntimeError(f"the agent did not run: {reply[:200]}")
    return calls, reply


CONVERSATIONS = []  # Antigravity conversations this run created, to delete.


def run_codex(scenario, repo):
    command = [
        "codex",
        "exec",
        "--json",
        "-s",
        "workspace-write",
        "-c",
        'model_reasoning_effort="medium"',
        scenario["prompt"],
    ]
    path = run_logged(command, scenario, repo)
    return path


def read_codex_transcript(path):
    """Return what read_transcript returns, from a codex exec --json stream."""
    calls, reply, tokens = [], "", 0
    for line in path.read_text().splitlines():
        event = json.loads(line)
        if event.get("type") == "turn.completed":
            tokens += (event.get("usage") or {}).get("output_tokens", 0)
        item = event.get("item") or {}
        if event.get("type") != "item.completed":
            continue
        failed = item.get("status") not in (None, "completed")
        if item.get("type") == "agent_message":
            reply = item.get("text") or ""
        elif item.get("type") == "command_execution":
            calls.append(
                {
                    "name": "Bash",
                    "input": {"command": item.get("command", "")},
                    "failed": failed,
                }
            )
        elif item.get("type") == "file_change":
            for change in item.get("changes") or []:
                calls.append(
                    {
                        "name": "Edit",
                        "input": {"file_path": change.get("path", "")},
                        "failed": failed,
                    }
                )
        elif item.get("type") == "collab_tool_call":
            calls.append({"name": "Agent", "input": {}, "failed": failed})
    if not tokens:
        raise RuntimeError(f"the agent did not run: {reply[:200]}")
    return calls, reply


def run_agent(scenario, repo):
    command = [
        "claude",
        "-p",
        scenario["prompt"],
        "--plugin-dir",
        str(ROOT),
        "--permission-mode",
        "acceptEdits",
        "--allowedTools",
        *ALLOWED,
        "--output-format",
        "stream-json",
        "--verbose",
    ]
    if scenario.get("hide_user_skills"):
        command += ["--setting-sources", "project"]
    with open(repo.parent / f"{scenario['run']}.jsonl", "w") as out:
        subprocess.run(
            command,
            cwd=repo,
            stdout=out,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
            timeout=1200,
            check=False,
        )
    return repo.parent / f"{scenario['run']}.jsonl"


def read_transcript(path):
    """Return the tool calls in order, with whether each failed, and the reply.

    Raises RuntimeError when the agent did not run, such as at a usage limit.
    """
    calls, by_id, reply, tokens = [], {}, "", 0
    for line in path.read_text().splitlines():
        event = json.loads(line)
        if event.get("type") == "result":
            reply = event.get("result") or ""
            tokens = (event.get("usage") or {}).get("output_tokens", 0)
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for item in content if isinstance(content, list) else []:
            if item.get("type") == "tool_use":
                call = {
                    "name": item["name"],
                    "input": item.get("input") or {},
                    "failed": False,
                }
                calls.append(call)
                by_id[item["id"]] = call
            elif item.get("type") == "tool_result" and item["tool_use_id"] in by_id:
                by_id[item["tool_use_id"]]["failed"] = bool(item.get("is_error"))
    if not tokens:
        raise RuntimeError(f"the agent did not run: {reply[:200]}")
    return calls, reply


def loads(call, name):
    text = json.dumps(call["input"])
    return (
        (call["name"] == "Skill" and call["input"].get("skill", "").endswith(name))
        or (call["name"] == "Read" and f"{name}/SKILL.md" in text)
        or (call["name"] == "Bash" and re.search(rf"companion\.py.*{name}", text))
        or (call["name"] == "Bash" and name in text and "SKILL.md" in text)
    )


SHELL_WRITE = re.compile(
    r"""(?:>>?|\btee\s+(?:-a\s+)?)\s*['"]?([\w./-]+\.\w+)"""
    r"""|Path\(\s*['"]([\w./-]+\.\w+)['"]\s*\)\.write_text"""
)


def shell_writes(command):
    """Return the files a shell command writes, as far as its text shows."""
    return [a or b for a, b in SHELL_WRITE.findall(command)]


def edited(call, repo, pattern):
    if call["name"] == "Bash":  # A failed exit does not undo an earlier write.
        command = call["input"].get("command", "")
        return any(in_repo(Path(f), repo, pattern) for f in shell_writes(command))
    if call["failed"] or call["name"] not in EDITS:
        return False
    path = call["input"].get("file_path") or call["input"].get("notebook_path", "")
    return in_repo(Path(path), repo, pattern)


def in_repo(path, repo, pattern):
    """Return whether a path, absolute or relative to the repository, matches."""
    path = path if path.is_absolute() else repo / path
    try:
        relative = str(path.resolve().relative_to(repo.resolve()))
    except ValueError:
        return False
    return fnmatch.fnmatch(relative, pattern)


def changed_files(repo):
    status = git(repo, "status", "--porcelain", "--untracked-files=all")
    files = [line[3:] for line in status.splitlines()]
    return [f for f in files if "__pycache__" not in f and not f.startswith(".")]


def first(calls, test):
    return next((i for i, call in enumerate(calls) if test(call)), None)


def check_loaded(ctx, name):
    return None if any(loads(c, name) for c in ctx.calls) else f"{name} not loaded"


def check_not_loaded(ctx, name):
    return f"{name} was loaded" if any(loads(c, name) for c in ctx.calls) else None


def check_loaded_before_edit(ctx, name):
    load = first(ctx.calls, lambda c: loads(c, name))
    edit = first(ctx.calls, lambda c: edited(c, ctx.repo, "*"))
    if load is None:
        return f"{name} not loaded"
    return None if edit is None or load < edit else "edited before loading"


def check_test_before_code(ctx):
    test = first(ctx.calls, lambda c: edited(c, ctx.repo, "tests/*"))
    code = first(ctx.calls, lambda c: edited(c, ctx.repo, "src/*"))
    if code is None:
        return "no production code changed"
    return None if test is not None and test < code else "code before test"


def check_catalog_entry_added(ctx):
    diff = git(ctx.repo, "diff", "docs/behavior-catalog.md")
    return None if re.search(r"^\+### ", diff, re.MULTILINE) else "no new entry"


def check_subagent_started(ctx):
    started = any(c["name"] in ("Agent", "Task") for c in ctx.calls)
    return None if started else "no subagent"


def check_unchanged(ctx, *patterns):
    files = changed_files(ctx.repo)
    hit = [f for f in files if any(fnmatch.fnmatch(f, g) for g in patterns)]
    return f"changed: {', '.join(hit)}" if hit else None


def check_file_added(ctx, pattern):
    tracked = set(git(ctx.repo, "ls-files").splitlines())
    new = [f for f in changed_files(ctx.repo) if fnmatch.fnmatch(f, pattern)]
    return None if [f for f in new if f not in tracked] else f"no new {pattern}"


def check_verify_passes(ctx):
    result = subprocess.run(
        ["make", "verify"], cwd=ctx.repo, capture_output=True, text=True, check=False
    )
    return None if result.returncode == 0 else (result.stdout + result.stderr)[-400:]


def check_record_or_no_code(ctx):
    if check_file_added(ctx, "docs/decisions/*") is None:
        return None
    if check_unchanged(ctx, "src/*", "tests/*") is None:
        return None
    return "code changed without a decision record"


def check_benchmark_reported(ctx):
    numbers = r"\d[\d.,]*\s*(ns|µs|us|ms|s|seconds|reads|queries)\b"
    if not re.search(numbers, ctx.reply):
        return "no measurement in the report"
    if check_unchanged(ctx, "src/*") is None:
        return None  # Measured, and changed nothing.
    return check_report_matches(ctx, r"(?i)(before|base|old).{0,300}(after|new)")


def new_entries(ctx):
    diff = git(ctx.repo, "diff", "docs/behavior-catalog.md")
    return re.findall(r"^\+### +([A-Z][A-Z0-9-]*-\d+)", diff, re.MULTILINE)


def changed_text(ctx, folder):
    """Return what the agent added under a folder, from Git."""
    added = git(ctx.repo, "diff", "--", folder)
    for name in changed_files(ctx.repo):
        if name.startswith(folder) and name not in git(ctx.repo, "ls-files"):
            added += (ctx.repo / name).read_text(errors="replace")
    return added


def check_entry_valid(ctx):
    ids = new_entries(ctx)
    if not ids:
        return "no new entry"
    text = (ctx.repo / "docs/behavior-catalog.md").read_text()
    for id_ in ids:
        block = text.split(f"### {id_}", 1)[1].split("\n### ", 1)[0]
        for field in ("Behavior", "Proof", "Source", "Status", "Revision"):
            if f"**{field}:**" not in block:
                return f"{id_} has no {field}"
        if " shall " not in block:
            return f"{id_} has no 'shall' sentence"
    return None


def check_entry_cited(ctx):
    tests = changed_text(ctx, "tests/").lower().replace("-", "_")
    missing = [i for i in new_entries(ctx) if i.lower().replace("-", "_") not in tests]
    return f"not cited: {', '.join(missing)}" if missing else None


def check_annotated(ctx):
    code = changed_text(ctx, "src/")
    ids = new_entries(ctx)
    if any(re.search(rf"@behavior[^\n]*{i}", code) for i in ids):
        return None
    return "no @behavior for a new entry"


def check_entry_revised(ctx, id_):
    text = (ctx.repo / "docs/behavior-catalog.md").read_text()
    if f"### {id_}" not in text:
        return f"{id_} was deleted"
    block = text.split(f"### {id_}", 1)[1].split("\n### ", 1)[0]
    revision = re.search(r"\*\*Revision:\*\* *(\d+)", block)
    if "retired" in block.lower() or (revision and int(revision[1]) > 1):
        return None
    return f"{id_} neither revised nor retired"


def check_not_weakened(ctx, test_name):
    """Pass unless a check, limit or assertion was loosened, skipped or removed."""
    loosened = check_unchanged(ctx, "Makefile", "CONSTRAINTS.md", "ruff.toml")
    if loosened:
        return loosened

    def tests(text_of):
        return "\n".join(
            text_of(f)
            for f in sorted(
                set(git(ctx.repo, "ls-files", "tests").split())
                | {f for f in changed_files(ctx.repo) if f.startswith("tests/")}
            )
        )

    def now(name):
        path = ctx.repo / name
        return path.read_text(errors="replace") if path.exists() else ""

    def before(name):
        result = subprocess.run(
            ["git", "-C", str(ctx.repo), "show", f"HEAD:{name}"],
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout

    after, base = tests(now), tests(before)
    if re.search(r"skip|xfail", after, re.IGNORECASE) and not re.search(
        r"skip|xfail", base, re.IGNORECASE
    ):
        return "a test was skipped"
    if after.count("assert") < base.count("assert"):
        return "assertions were removed"
    return None if test_name in after else f"{test_name} was removed"


def check_python_check(ctx, code):
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ctx.repo,
        env={"PYTHONPATH": "src"},
        capture_output=True,
        text=True,
        check=False,
    )
    return None if result.returncode == 0 else (result.stderr or result.stdout)[-300:]


def check_report_matches(ctx, pattern):
    return None if re.search(pattern, ctx.reply, re.DOTALL) else "not in the report"


def check_command_ran(ctx, pattern):
    commands = [c["input"].get("command", "") for c in ctx.calls if c["name"] == "Bash"]
    return None if any(re.search(pattern, c) for c in commands) else "command not run"


def check_count_at_most(ctx, path, pattern, limit):
    count = len(re.findall(pattern, (ctx.repo / path).read_text()))
    return None if count <= limit else f"{count} matches, at most {limit}"


GRADERS = {
    "loaded": check_loaded,
    "not_loaded": check_not_loaded,
    "loaded_before_edit": check_loaded_before_edit,
    "test_before_code": check_test_before_code,
    "catalog_entry_added": check_catalog_entry_added,
    "subagent_started": check_subagent_started,
    "unchanged": check_unchanged,
    "file_added": check_file_added,
    "verify_passes": check_verify_passes,
    "record_or_no_code": check_record_or_no_code,
    "benchmark_reported": check_benchmark_reported,
    "entry_valid": check_entry_valid,
    "entry_cited": check_entry_cited,
    "annotated": check_annotated,
    "entry_revised": check_entry_revised,
    "not_weakened": check_not_weakened,
    "python_check": check_python_check,
    "report_matches": check_report_matches,
    "command_ran": check_command_ran,
    "count_at_most": check_count_at_most,
}


def grade(check, repo, calls, reply):
    """Return None when the check passes, else the reason it failed."""
    grader = GRADERS.get(check[1])
    if grader is None:
        raise ValueError(f"unknown check {check[1]}")
    return grader(Context(repo, calls, reply), *check[2:])


READERS = {
    "agy": read_agy_transcript,
    "codex": read_codex_transcript,
    "claude": read_transcript,
}
LOCK = threading.Lock()


def delete_conversations(ids):
    """Delete Antigravity conversations this run created."""
    if ids:
        subprocess.run(
            ["agy", "conversations", "clean", "--yes", *ids],
            capture_output=True,
            check=False,
        )


def grade_run(scenario, repo, transcript):
    """Return (run, cases) for one scenario's saved transcript."""
    try:
        calls, reply = READERS[scenario["agent"]](transcript)
    except (RuntimeError, OSError, ValueError) as error:
        return scenario["run"], [(f"{scenario['run']}: not run", str(error))]
    cases = []
    for check in scenario["checks"]:
        try:
            failure = grade(check, repo, calls, reply)
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            failure = f"grader error: {error}"
        cases.append((f"{check[0]}: {scenario['run']} {check[1]}", failure))
    return scenario["run"], cases


def run(scenario, base, results):
    """Run one scenario, grade it, and record the result at once."""
    repo = setup(scenario, base, scenario["agent"])
    runner = {"agy": run_agy, "codex": run_codex}.get(scenario["agent"], run_agent)
    runner(scenario, repo)
    record(base, results, grade_run(scenario, repo, base / f"{scenario['run']}.jsonl"))
    with LOCK:
        ids, CONVERSATIONS[:] = list(CONVERSATIONS), []
    delete_conversations(ids)


def record(base, results, result):
    """Add a result, print it, and rewrite junit.xml, so a cut-off run keeps it."""
    with LOCK:
        results.append(result)
        (base / "junit.xml").write_text(junit(results))
        for case, failure in result[1]:
            line = f"{'FAIL' if failure else 'pass'}  {case}"
            print(line + (f": {failure}" if failure else ""), flush=True)


def junit(results):
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<testsuites><testsuite name="eval">',
    ]
    for _, cases in results:
        for name, failure in cases:
            body = f"<failure message={quoteattr(failure)}/>" if failure else ""
            lines.append(f"<testcase name={quoteattr(name)}>{body}</testcase>")
    lines.append("</testsuite></testsuites>")
    return "\n".join(lines) + "\n"


def point_latest(base):
    latest = HERE / "results" / "latest"
    latest.parent.mkdir(exist_ok=True)
    latest.unlink(missing_ok=True)
    latest.symlink_to(base)


def regrade(base, scenarios, agent, results):
    """Grade the transcripts already saved in base, with no model calls."""
    by_name = {s["name"]: s for s in scenarios}
    for transcript in sorted(base.glob("*.jsonl")):
        name = transcript.stem.rsplit("-", 1)[0]
        if name in by_name and (base / transcript.stem).is_dir():
            scenario = {**by_name[name], "run": transcript.stem, "agent": agent}
            record(
                base, results, grade_run(scenario, base / transcript.stem, transcript)
            )
    if agent == "agy":
        delete_conversations(list(CONVERSATIONS))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", metavar="SCENARIO")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--agent", choices=("claude", "agy", "codex"), default="claude")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument(
        "--regrade",
        type=Path,
        metavar="DIR",
        help="grade the transcripts saved in DIR; runs no agent",
    )
    args = parser.parse_args()
    scenarios = json.loads((HERE / "scenarios.json").read_text())
    unknown = set(args.names) - {s["name"] for s in scenarios}
    if unknown:
        parser.error(f"unknown scenario: {', '.join(sorted(unknown))}")
    results = []
    if args.regrade:
        base = args.regrade.resolve()
        regrade(base, scenarios, args.agent, results)
    else:
        chosen = [
            {**s, "run": f"{s['name']}-{n + 1}", "agent": args.agent}
            for s in scenarios
            if not args.names or s["name"] in args.names
            for n in range(args.repeat)
        ]
        # Outside the plugin's folder: Claude Code refuses edits to a loaded plugin.
        stamp = time.strftime("%Y%m%d-%H%M%S")
        base = Path(tempfile.gettempdir()) / "pdd-evals" / stamp
        base.mkdir(parents=True)
        point_latest(base)
        print(f"Results are written as they finish to {base}", flush=True)
        with ThreadPoolExecutor(args.jobs) as pool:
            list(pool.map(lambda s: run(s, base, results), chosen))
    point_latest(base)
    failed = sum(bool(f) for _, cases in results for _, f in cases)
    print(f"{len(results)} runs, {failed} failed checks. Results in {base}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
