import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import install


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
        section = (install.ROOT / "adapters/AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual((self.project / "AGENTS.md").read_text(encoding="utf-8"), section)
        self.assertEqual((self.project / ".gitignore").read_bytes(), b"/specs/\n")
        code, output = self.install()
        self.assertEqual(code, 0)
        self.assertNotIn("wrote", output)

    def test_update_ignores_only_root_specs_and_preserves_existing_rules(self):
        self.git("init")
        self.install()
        ignore_file = self.project / ".gitignore"
        ignore_file.write_bytes(b"# Project rules\r\n/build/")

        self.assertEqual(self.install()[0], 0)
        self.assertEqual(ignore_file.read_bytes(), b"# Project rules\r\n/build/\r\n/specs/\r\n")
        self.git("check-ignore", "--", "specs/001-feature/spec.md")
        result = subprocess.run(
            ["git", "-C", self.project, "check-ignore", "--", "src/specs/grammar.md"],
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertEqual(ignore_file.read_bytes().count(b"/specs/"), 1)

    def test_appends_to_existing_agents_file_with_uncommitted_edits(self):
        agents_file = self.project / "AGENTS.md"
        agents_file.write_bytes(b"# Our rules\r\n")
        self.git("init")
        self.git("add", "AGENTS.md")
        self.git("commit", "-m", "Add project rules")
        existing = b"# Our rules\r\n\r\nSee `.foundry/workflow/` for context."
        agents_file.write_bytes(existing)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertIn("appended Foundry section to AGENTS.md", output)
        section = (install.ROOT / "adapters/AGENTS.md").read_text(encoding="utf-8")
        expected = existing + b"\r\n\r\n" + section.replace("\n", "\r\n").encode("utf-8")
        self.assertEqual(agents_file.read_bytes(), expected)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertEqual(agents_file.read_bytes(), expected)

    def test_reports_when_agents_file_cannot_be_updated(self):
        agents_file = self.project / "AGENTS.md"
        agents_file.mkdir()

        code, output = self.install()
        self.assertEqual(code, 1)
        self.assertIn(f"Could not install the Foundry section in {agents_file.resolve()}", output)
        self.assertNotIn("is installed", output)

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
