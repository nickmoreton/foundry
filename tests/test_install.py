import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import install  # noqa: E402


class InstallTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        self.step = self.project / ".foundry/workflow/1-spec.md"

    def git(self, *args):
        subprocess.run(
            ["git", "-C", self.project, "-c", "user.name=t", "-c", "user.email=t@example.com",
             "-c", "commit.gpgsign=false", *args],
            check=True, capture_output=True,
        )

    def install(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = install.main([str(self.project), *args])
        return code, out.getvalue()

    def test_installs_every_file_and_can_be_repeated(self):
        self.assertEqual(self.install()[0], 0)
        for path in install.files_to_install(install.SKILL_FOLDERS):
            self.assertTrue((self.project / path).is_file(), path)
        self.assertTrue((self.project / "AGENTS.md").is_file())
        code, output = self.install()
        self.assertEqual(code, 0)
        self.assertNotIn("wrote", output)

    def test_keeps_an_existing_agents_file(self):
        (self.project / "AGENTS.md").write_text("Our rules\n")
        _, output = self.install()
        self.assertEqual((self.project / "AGENTS.md").read_text(), "Our rules\n")
        self.assertIn("## Foundry workflow", output)

    def test_refuses_to_overwrite_uncommitted_edits(self):
        self.install()
        self.step.write_text("local edit")
        self.assertEqual(self.install()[0], 1)
        self.assertEqual(self.step.read_text(), "local edit")
        self.assertEqual(self.install("--force")[0], 0)
        self.assertNotEqual(self.step.read_text(), "local edit")

    def test_updates_committed_files(self):
        self.install()
        self.step.write_text("older version")
        self.git("init")
        self.git("add", ".")
        self.git("commit", "-m", "Older version")
        self.assertEqual(self.install()[0], 0)
        self.assertNotEqual(self.step.read_text(), "older version")

    def test_installs_one_agent_and_adds_the_other_later(self):
        claude = self.project / ".claude/skills/foundry-spec/SKILL.md"
        codex = self.project / ".agents/skills/foundry-spec/SKILL.md"
        self.install("--agent", "claude")
        self.assertTrue(claude.exists())
        self.assertFalse(codex.exists())

        self.install()
        self.assertFalse(codex.exists(), "an update must not add another agent")

        claude.write_text("older version")
        self.install("--agent", "codex", "--force")
        self.assertTrue(codex.exists())
        self.assertNotEqual(claude.read_text(), "older version")

    def test_only_the_user_can_start_a_step(self):
        self.install()
        claude = list((self.project / ".claude/skills").glob("*/SKILL.md"))
        codex = list((self.project / ".agents/skills").glob("*/SKILL.md"))
        self.assertEqual((len(claude), len(codex)), (4, 4))
        for skill in claude:
            self.assertIn("disable-model-invocation: true", skill.read_text())
        for skill in codex:
            policy = skill.parent / "agents/openai.yaml"
            self.assertIn("allow_implicit_invocation: false", policy.read_text())

    def test_skills_point_at_files_that_exist(self):
        self.install()
        for skill in self.project.glob(".*/skills/*/SKILL.md"):
            step = skill.read_text().split("`")[1]
            self.assertTrue((self.project / step).is_file(), step)


if __name__ == "__main__":
    unittest.main()
