"""Tests companion.py against a local repository, with no network."""

import contextlib
from concurrent.futures import ThreadPoolExecutor
import io
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar
from unittest import mock

import companion

SKILL = Path(__file__).resolve().parent.parent


class CompanionTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.base = Path(folder.name).resolve()
        for name in ("home", "project", "origin"):
            (self.base / name).mkdir()
        os.chdir(self.base / "project")
        self.write(self.base / "origin" / "skills" / "a-skill")
        git = [
            "git",
            "-C",
            str(self.base / "origin"),
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.com",
            "-c",
            "commit.gpgsign=false",
        ]
        for args in (
            ["init", "-q"],
            ["add", "."],
            ["-c", "core.hooksPath=/dev/null", "commit", "-qm", "x"],
        ):
            subprocess.run([*git, *args], check=True)
        commit = subprocess.run(
            [*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True
        ).stdout.strip()
        for patch in (
            mock.patch.dict(
                os.environ, HOME=str(self.base / "home"), XDG_CACHE_HOME=""
            ),
            mock.patch.object(companion, "REPOSITORY", str(self.base / "origin")),
            mock.patch.object(companion, "COMMIT", commit),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def write(self, folder):
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(f"---\nname: {folder.name}\n---\n")

    def find(self, *names):
        output = io.StringIO()
        with (
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            code = companion.main(list(names))
        return code, output.getvalue().strip()

    def offline(self):
        return mock.patch.object(companion, "REPOSITORY", str(self.base / "gone"))

    def test_the_pinned_copy_wins_over_a_local_one(self):
        self.write(self.base / "home/.claude/skills/a-skill")
        self.assertIn(".cache", self.find("a-skill")[1])

    def test_offline_falls_back_to_a_local_copy(self):
        self.write(self.base / "home/.claude/skills/a-skill")
        with self.offline():
            self.assertIn("home/.claude/skills/a-skill", self.find("a-skill")[1])
            self.assertEqual(self.find("--fetch", "a-skill"), (1, ""))

    def test_offline_local_copy_is_found_from_a_subfolder(self):
        self.write(self.base / "project/.agents/skills/a-skill")
        (self.base / "project/.git").mkdir()
        (self.base / "project/sub").mkdir()
        os.chdir(self.base / "project/sub")
        with self.offline():
            self.assertIn("project/.agents/skills/a-skill", self.find("a-skill")[1])

    def test_offline_ignores_a_file_that_is_not_the_skill(self):
        self.write(self.base / "home/.claude/skills/a-skill")
        (self.base / "home/.claude/skills/a-skill/SKILL.md").write_text("x")
        with self.offline():
            self.assertEqual(self.find("a-skill")[0], 1)

    def test_a_missing_skill_is_fetched_once(self):
        code, path = self.find("a-skill")
        self.assertEqual(code, 0)
        self.assertTrue(Path(path).is_file())
        with mock.patch.object(companion, "git", side_effect=AssertionError):
            self.assertEqual(self.find("a-skill"), (0, path))

    def test_git_variables_cannot_redirect_the_fetch(self):
        victim = self.base / "victim"
        subprocess.run(["git", "init", "-q", str(victim)], check=True)
        with mock.patch.dict(os.environ, GIT_DIR=str(victim / ".git")):
            self.assertEqual(self.find("a-skill")[0], 0)
        head = (victim / ".git" / "HEAD").read_text()
        self.assertIn("ref:", head)

    def test_parallel_first_runs_all_succeed(self):

        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda _: companion.checkout(), range(4)))
        for folder in results:
            self.assertTrue((folder / "skills/a-skill/SKILL.md").is_file())
        leftovers = [
            p for p in results[0].parent.iterdir() if p.name.startswith(".fetch-")
        ]
        self.assertEqual(leftovers, [])

    def test_failures_are_not_a_pass(self):
        self.assertEqual(self.find("no-such-skill"), (1, ""))
        self.assertEqual(self.find("../escape"), (2, ""))
        self.assertEqual(self.find(), (2, ""))

    def test_a_failed_fetch_is_retried(self):
        with self.offline():
            self.assertEqual(self.find("a-skill"), (1, ""))
        self.assertEqual(self.find("a-skill")[0], 0)


class SizeTest(unittest.TestCase):
    """Limits on what the skill costs an agent, at about 4 characters a token."""

    LIMITS: ClassVar[dict] = {"description": 450, "SKILL.md": 6000, "reference": 8000}

    def test_a_behavior_change_loads_little(self):
        """What a typical change reads: the skill, then the entry format."""
        loaded = (SKILL / "SKILL.md").read_text() + (
            SKILL / "references/entry.md"
        ).read_text()
        self.assertLessEqual(len(loaded), 8000)

    def test_context_cost_stays_within_limits(self):
        skill = (SKILL / "SKILL.md").read_text()
        description = re.search(r"^description: (.+)$", skill, re.MULTILINE)[1]
        self.assertLessEqual(len(description), self.LIMITS["description"])
        self.assertLessEqual(len(skill), self.LIMITS["SKILL.md"])
        for file in (SKILL / "references").rglob("*.md"):
            with self.subTest(file.name):
                self.assertLessEqual(len(file.read_text()), self.LIMITS["reference"])


if __name__ == "__main__":
    unittest.main()
