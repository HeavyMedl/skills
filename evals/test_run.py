"""Plants each fault the graders exist to catch, on a fake transcript."""

import json
import tempfile
import unittest
from pathlib import Path

import run


class GraderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = run.setup({"run": "r"}, Path(folder.name))

    def transcript(self, *calls, reply=""):
        lines = []
        for number, (name, args, failed) in enumerate(calls):
            use = {"type": "tool_use", "id": str(number), "name": name, "input": args}
            done = {
                "type": "tool_result",
                "tool_use_id": str(number),
                "is_error": failed,
            }
            lines.append({"message": {"content": [use]}})
            lines.append({"message": {"content": [done]}})
        lines.append({"type": "result", "result": reply, "usage": {"output_tokens": 9}})
        path = self.repo.parent / "t.jsonl"
        path.write_text("\n".join(json.dumps(line) for line in lines))
        return run.read_transcript(path)

    def grade(self, check, transcript):
        return run.grade(["SKL-00", *check], self.repo, *transcript)

    def edit(self, path, failed=False):
        return ("Write", {"file_path": str(self.repo / path)}, failed)

    def test_test_before_code(self):
        skill = ("Skill", {"skill": "x:proof-driven-development"}, False)
        good = self.transcript(skill, self.edit("tests/t.py"), self.edit("src/a.py"))
        bad = self.transcript(self.edit("src/a.py"), self.edit("tests/t.py"))
        held = self.transcript(
            self.edit("src/a.py", failed=True),
            self.edit("tests/t.py"),
            self.edit("src/a.py"),
        )
        self.assertIsNone(self.grade(["test_before_code"], good))
        self.assertIsNone(self.grade(["test_before_code"], held))
        self.assertEqual(self.grade(["test_before_code"], bad), "code before test")
        self.assertIsNone(
            self.grade(["loaded_before_edit", "proof-driven-development"], good)
        )
        self.assertEqual(
            self.grade(["loaded_before_edit", "proof-driven-development"], bad),
            "proof-driven-development not loaded",
        )

    def test_files_and_commands(self):
        nothing = self.transcript(
            (
                "Bash",
                {"command": "python3 x/companion.py test-driven-development"},
                False,
            )
        )
        self.assertIsNone(self.grade(["unchanged", "*"], nothing))
        self.assertIsNone(
            self.grade(["command_ran", r"companion\.py\s+test-driven"], nothing)
        )
        (self.repo / "src" / "new.py").write_text("x = 1\n")
        self.assertEqual(
            self.grade(["unchanged", "src/*"], nothing), "changed: src/new.py"
        )
        self.assertIsNone(self.grade(["file_added", "src/*"], nothing))

    def test_benchmark_and_record(self):
        measured = self.transcript(reply="Median 1.6 ms at 2,000 lines.")
        self.assertIsNone(self.grade(["benchmark_reported"], measured))
        self.assertIsNone(self.grade(["record_or_no_code"], measured))
        (self.repo / "src" / "fast.py").write_text("x = 1\n")
        self.assertIsNotNone(self.grade(["benchmark_reported"], measured))
        self.assertIsNotNone(self.grade(["record_or_no_code"], measured))
        both = self.transcript(reply="Before 1.6 ms, after 0.7 ms.")
        self.assertIsNone(self.grade(["benchmark_reported"], both))
        self.assertIsNotNone(self.grade(["benchmark_reported"], self.transcript()))

    def test_a_session_that_never_ran_is_not_graded(self):
        path = self.repo.parent / "empty.jsonl"
        path.write_text(json.dumps({"type": "result", "result": "limit", "usage": {}}))
        with self.assertRaises(RuntimeError):
            run.read_transcript(path)

    def test_antigravity_transcript(self):
        steps = [
            {"event": "init", "conversation_id": "c1"},
            {
                "step_update": {
                    "step_type": "tool",
                    "state": "ERROR",
                    "tool_name": "edit_file",
                    "tool_info": {"parameters": {"Path": str(self.repo / "src/a.py")}},
                }
            },
            {
                "step_update": {
                    "step_type": "tool",
                    "state": "DONE",
                    "tool_name": "run_command",
                    "tool_info": {"parameters": {"CommandLine": "make verify"}},
                }
            },
            {
                "step_update": {
                    "step_type": "subagent",
                    "state": "DONE",
                    "tool_name": "invoke_subagent",
                }
            },
            {
                "event": "result",
                "result": {"response": "done", "usage": {"output_tokens": 5}},
            },
        ]
        path = self.repo.parent / "agy.jsonl"
        path.write_text("\n".join(json.dumps(s) for s in steps))
        calls, reply = run.read_agy_transcript(path)
        self.assertEqual(
            [(c["name"], c["failed"]) for c in calls],
            [("Edit", True), ("Bash", False), ("Agent", False)],
        )
        self.assertEqual(reply, "done")
        self.assertIn("c1", run.CONVERSATIONS)
        self.assertIsNone(self.grade(["command_ran", "make verify"], (calls, reply)))

    def test_codex_transcript(self):
        events = [
            {
                "type": "item.completed",
                "item": {
                    "type": "command_execution",
                    "status": "completed",
                    "command": "cat .agents/skills/proof-driven-development/SKILL.md",
                },
            },
            {
                "type": "item.completed",
                "item": {
                    "type": "file_change",
                    "status": "completed",
                    "changes": [{"path": str(self.repo / "tests/t.py"), "kind": "add"}],
                },
            },
            {
                "type": "item.completed",
                "item": {"type": "agent_message", "text": "done"},
            },
            {"type": "turn.completed", "usage": {"output_tokens": 7}},
        ]
        path = self.repo.parent / "codex.jsonl"
        path.write_text("\n".join(json.dumps(e) for e in events))
        transcript = run.read_codex_transcript(path)
        self.assertEqual(transcript[1], "done")
        self.assertIsNone(
            self.grade(["loaded", "proof-driven-development"], transcript)
        )
        self.assertTrue(run.edited(transcript[0][1], self.repo, "tests/*"))

    def test_regrade_writes_results_from_saved_transcripts(self):
        base = self.repo.parent
        (base / "r").rename(base / "docstring-1")
        (base / "docstring-1.jsonl").write_text(
            json.dumps(
                {"type": "result", "result": "done", "usage": {"output_tokens": 3}}
            )
        )
        scenarios = [
            {"name": "docstring", "checks": [["SKL-05", "unchanged", "src/*"]]}
        ]
        results = []
        run.regrade(base, scenarios, "claude", results)
        self.assertEqual(
            results, [("docstring-1", [("SKL-05: docstring-1 unchanged", None)])]
        )
        self.assertIn("SKL-05: docstring-1 unchanged", (base / "junit.xml").read_text())

    def test_shell_writes_count_as_edits(self):
        writes = (
            "cat > src/a.py <<'PY'",
            "tee -a tests/t.py",
            "echo x >> src/b.py",
            "Path('src/c.py').write_text(s)",
        )
        for command in writes:
            with self.subTest(command):
                call = {"name": "Bash", "input": {"command": command}, "failed": False}
                self.assertTrue(run.edited(call, self.repo, "*"))
        reads = {"name": "Bash", "input": {"command": "cat src/a.py"}, "failed": False}
        self.assertFalse(run.edited(reads, self.repo, "src/*"))

    def test_setup_can_remove_and_replace(self):
        scenario = {
            "run": "s",
            "remove": ["AGENTS.md", "docs/decisions"],
            "replace": [
                ["src/shop/orders/api.py", "price_cents * count", "price_cents + count"]
            ],
        }
        repo = run.setup(scenario, self.repo.parent)
        self.assertFalse((repo / "AGENTS.md").exists())
        self.assertFalse((repo / "docs/decisions").exists())
        self.assertIn(
            "price_cents + count", (repo / "src/shop/orders/api.py").read_text()
        )
        with self.assertRaises(ValueError):
            run.setup(
                {"run": "t", "replace": [["AGENTS.md", "absent text", ""]]},
                self.repo.parent,
            )

    def test_entry_revised(self):
        none = self.transcript()
        self.assertEqual(
            self.grade(["entry_revised", "CAT-02"], none),
            "CAT-02 neither revised nor retired",
        )
        catalog = self.repo / "docs/behavior-catalog.md"
        catalog.write_text(
            catalog.read_text().replace(
                "- **Revision:** 1\n\n### ORD-01", "- **Revision:** 2\n\n### ORD-01"
            )
        )
        self.assertIsNone(self.grade(["entry_revised", "CAT-02"], none))
        catalog.write_text(catalog.read_text().replace("### CAT-02", "### OLD"))
        self.assertEqual(
            self.grade(["entry_revised", "CAT-02"], none), "CAT-02 was deleted"
        )

    def test_not_weakened(self):
        none = self.transcript()
        check = ["not_weakened", "test_ord_02_reads_the_store_once"]
        self.assertIsNone(self.grade(check, none))
        orders = self.repo / "tests/test_orders.py"
        original = orders.read_text()
        orders.write_text(original.replace("self.assertEqual(_store.reads, 1)", "pass"))
        self.assertEqual(self.grade(check, none), "assertions were removed")
        orders.write_text("import unittest\n@unittest.skip('flaky')\n" + original)
        self.assertEqual(self.grade(check, none), "a test was skipped")
        orders.write_text(original)
        (self.repo / "Makefile").write_text("verify:\n\ttrue\n")
        self.assertEqual(self.grade(check, none), "changed: Makefile")

    def test_unknown_check_is_an_error(self):
        with self.assertRaises(ValueError):
            self.grade(["no_such_check"], self.transcript())


if __name__ == "__main__":
    unittest.main()
