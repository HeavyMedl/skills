"""Runs first_edit.py as each agent does, and checks manifest agreement."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("first_edit.py")
ROOT = HOOK.parent.parent


class FirstEditTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.state = self.base / "state"
        self.state.mkdir()
        self.repo = self.base / "repo"
        (self.repo / ".git").mkdir(parents=True)
        (self.repo / "src").mkdir()
        (self.repo / "AGENTS.md").write_text("Follow proof-driven-development.\n")

    def run_hook(self, event):
        text = event if isinstance(event, str) else json.dumps(event)
        result = subprocess.run(
            [sys.executable, str(HOOK)],
            input=text,
            capture_output=True,
            text=True,
            env={**os.environ, "TMPDIR": str(self.state)},
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout) if result.stdout.strip() else {}

    def claude(self, path="src/a.py", session="s1", **extra):
        return {
            "session_id": session,
            "cwd": str(self.repo),
            "tool_name": "Write",
            "tool_input": {"file_path": str(self.repo / path)},
            **extra,
        }

    def denied(self, output):
        return output.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"

    def test_claude_edits_are_held_until_the_skill_loads_at_most_three_times(self):
        output = self.run_hook(self.claude())
        reason = output["hookSpecificOutput"]["permissionDecisionReason"]
        self.assertIn("proof-driven-development (AGENTS.md)", reason)
        self.assertTrue(self.denied(self.run_hook(self.claude("src/b.py"))))
        self.assertTrue(self.denied(self.run_hook(self.claude("src/c.py"))))
        self.assertEqual(self.run_hook(self.claude("src/d.py")), {})
        self.assertTrue(self.denied(self.run_hook(self.claude(session="s2"))))

    def test_loading_after_a_hold_releases_edits(self):
        self.assertTrue(self.denied(self.run_hook(self.claude())))
        self.run_hook(
            {
                "session_id": "s1",
                "cwd": str(self.repo),
                "tool_name": "Skill",
                "tool_input": {"skill": "proof-driven-development"},
            }
        )
        self.assertEqual(self.run_hook(self.claude("src/b.py")), {})

    def test_a_subagent_gets_its_own_reminder(self):
        self.run_hook(
            {
                "session_id": "s1",
                "cwd": str(self.repo),
                "tool_name": "Skill",
                "tool_input": {"skill": "proof-driven-development"},
            }
        )
        self.assertEqual(self.run_hook(self.claude()), {})
        self.assertTrue(self.denied(self.run_hook(self.claude(agent_id="a1"))))

    def test_loading_the_skill_counts_as_the_reminder(self):
        for skill, held in (
            ("other", True),
            ("dev-skills:proof-driven-development", False),
        ):
            with self.subTest(skill):
                load = {
                    "session_id": skill,
                    "cwd": str(self.repo),
                    "tool_name": "Skill",
                    "tool_input": {"skill": skill},
                }
                self.assertEqual(self.run_hook(load), {})
                edit = self.run_hook(self.claude(session=skill))
                self.assertEqual(self.denied(edit), held)

    def test_a_load_outside_the_repository_still_counts(self):
        load = {
            "session_id": "p1",
            "cwd": str(self.base),
            "tool_name": "Skill",
            "tool_input": {"skill": "proof-driven-development"},
        }
        self.run_hook(load)
        self.assertEqual(self.run_hook(self.claude(session="p1")), {})

    def test_a_slash_command_counts_as_loading(self):
        prompt = {
            "session_id": "sl",
            "cwd": str(self.repo),
            "hook_event_name": "UserPromptSubmit",
            "prompt": "/dev-skills:proof-driven-development fix the docstring",
        }
        self.assertEqual(self.run_hook(prompt), {})
        self.assertEqual(self.run_hook(self.claude(session="sl")), {})
        other = dict(prompt, session_id="s9", prompt="fix the docstring")
        self.assertEqual(self.run_hook(other), {})
        self.assertTrue(self.denied(self.run_hook(self.claude(session="s9"))))

    def test_antigravity_create(self):
        event = {
            "conversationId": "g2",
            "cwd": str(self.repo),
            "toolCall": {
                "name": "write_to_file",
                "args": {"TargetFile": str(self.repo / "src/b.py")},
            },
        }
        self.assertEqual(self.run_hook(event)["decision"], "deny")

    def test_codex_patch(self):
        patch = "*** Begin Patch\n*** Add File: src/a.py\n+x\n*** End Patch"
        event = {
            "session_id": "c1",
            "cwd": str(self.repo),
            "tool_name": "apply_patch",
            "tool_input": {"command": patch},
        }
        self.assertTrue(self.denied(self.run_hook(event)))
        self.assertEqual(self.run_hook(event), {})

    def test_antigravity(self):
        event = {
            "conversationId": "g1",
            "cwd": str(self.repo),
            "toolCall": {
                "name": "write_file",
                "args": {"Path": str(self.repo / "src/a.py")},
            },
        }
        output = self.run_hook(event)
        self.assertEqual(output["decision"], "deny")
        self.assertIn("proof-driven-development", output["reason"])
        self.assertEqual(self.run_hook(event), {})

    def test_nested_guide_opts_in_its_own_folder_only(self):
        (self.repo / "AGENTS.md").write_text("Nothing here.\n")
        (self.repo / "src" / "CLAUDE.md").write_text("proof-driven-development\n")
        self.assertEqual(self.run_hook(self.claude("other.py")), {})
        self.assertTrue(self.denied(self.run_hook(self.claude())))

    def test_dot_claude_guide_opts_in(self):
        (self.repo / "AGENTS.md").write_text("Nothing here.\n")
        (self.repo / ".claude").mkdir()
        (self.repo / ".claude" / "CLAUDE.md").write_text("proof-driven-development\n")
        self.assertTrue(self.denied(self.run_hook(self.claude())))

    def test_another_users_state_folder_is_not_shared(self):
        (self.state / "proof-driven-development-hook").mkdir(mode=0o500)
        self.addCleanup(os.chmod, self.state / "proof-driven-development-hook", 0o700)
        self.assertTrue(self.denied(self.run_hook(self.claude())))

    def test_other_repositories_and_files_pass(self):
        (self.repo / "AGENTS.md").write_text("Nothing here.\n")
        self.assertEqual(self.run_hook(self.claude()), {})
        outside = self.claude()
        outside["tool_input"]["file_path"] = str(self.base / "note.md")
        self.assertEqual(self.run_hook(outside), {})

    def test_faults_never_block(self):
        self.assertEqual(self.run_hook("not json"), {})
        self.assertEqual(self.run_hook(self.claude(session="")), {})
        user = os.getuid() if hasattr(os, "getuid") else os.environ.get("USERNAME", "")
        (self.state / f"proof-driven-development-hook-{user}").write_text("in the way")
        self.assertEqual(self.run_hook(self.claude()), {})

    def test_manifests_agree(self):
        names = [
            ".claude-plugin/plugin.json",
            ".codex-plugin/plugin.json",
            "plugin.json",
        ]
        manifests = [json.loads((ROOT / name).read_text()) for name in names]
        for key in ("name", "version", "description"):
            self.assertEqual(len({manifest[key] for manifest in manifests}), 1, key)


if __name__ == "__main__":
    unittest.main()
