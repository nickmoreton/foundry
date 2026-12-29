import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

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

    def marked_agents_section(self, newline=b"\n"):
        body = (install.ROOT / "adapters/AGENTS.md").read_bytes().splitlines()
        return newline.join([
            b"<!-- Foundry workflow start -->",
            *body,
            b"<!-- Foundry workflow end -->",
            b"",
        ])

    def test_installs_every_file_and_can_be_repeated(self):
        self.assertEqual(self.install()[0], 0)
        files = install.files_to_install(install.SKILL_FOLDERS)
        for path in files:
            self.assertTrue((self.project / path).is_file(), path)
        with (install.ROOT / "pyproject.toml").open("rb") as pyproject:
            version = tomllib.load(pyproject)["project"]["version"]
        self.assertEqual((self.project / ".foundry/VERSION").read_text(), f"{version}\n")
        manifest = self.project / install.MANIFEST
        self.assertEqual(json.loads(manifest.read_text()), sorted(p.as_posix() for p in files))
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), self.marked_agents_section())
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
        expected = existing + b"\r\n\r\n" + self.marked_agents_section(b"\r\n")
        self.assertEqual(agents_file.read_bytes(), expected)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertEqual(agents_file.read_bytes(), expected)

    def test_refreshes_marked_section_and_preserves_project_rules(self):
        agents_file = self.project / "AGENTS.md"
        before = b"# Project rules\r\n\r\n"
        after = b"\r\n## More project rules\r\n\r\nKeep this line."
        agents_file.write_bytes(before + (
            b"<!-- Foundry workflow start -->\r\n"
            b"## Foundry workflow\r\n\r\nOld instructions.\r\n"
            b"<!-- Foundry workflow end -->\r\n"
        ) + after)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertIn("updated Foundry section in AGENTS.md", output)
        self.assertEqual(agents_file.read_bytes(), before + self.marked_agents_section(b"\r\n") + after)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertNotIn("updated Foundry section", output)

    def test_migrates_unchanged_legacy_section(self):
        agents_file = self.project / "AGENTS.md"
        legacy = (install.ROOT / "scripts/legacy-agents-section.md").read_bytes()
        before = b"# Project rules\r\n\r\n"
        after = b"\r\n## More project rules\r\n\r\nKeep this line."
        agents_file.write_bytes(before + legacy.replace(b"\n", b"\r\n") + after)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertIn("migrated Foundry section in AGENTS.md", output)
        self.assertEqual(agents_file.read_bytes(), before + self.marked_agents_section(b"\r\n") + after)

    def test_leaves_edited_legacy_section_alone(self):
        agents_file = self.project / "AGENTS.md"
        legacy = (install.ROOT / "scripts/legacy-agents-section.md").read_bytes()
        for edited in (
            legacy.replace(b"agree what to build", b"agree how to review requirements"),
            legacy + b"\n### Project rules for Foundry\n\nKeep this line.\n",
        ):
            with self.subTest(edited=edited):
                agents_file.write_bytes(edited)
                code, output = self.install("--force")
                self.assertEqual(code, 0, output)
                self.assertIn("Skipped the legacy Foundry section in AGENTS.md", output)
                self.assertIn("on separate lines to enable updates", output)
                self.assertEqual(agents_file.read_bytes(), edited)

    def test_leaves_incomplete_marker_pair_alone(self):
        agents_file = self.project / "AGENTS.md"
        existing = b"# Project rules\n\n<!-- Foundry workflow start -->\nProject notes.\n"
        agents_file.write_bytes(existing)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertIn("its markers are invalid", output)
        self.assertEqual(agents_file.read_bytes(), existing)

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
        version_file = self.project / ".foundry/VERSION"
        version_file.write_text("0.0.0\n")
        self.git("init")
        self.git("add", ".")
        self.git("commit", "-m", "Older version")
        self.assertEqual(self.install()[0], 0)
        self.assertNotEqual(self.step.read_text(), "older version")
        self.assertNotEqual(version_file.read_text(), "0.0.0\n")

    def test_update_removes_obsolete_installed_files(self):
        skill = install.ROOT / "adapters/skills/foundry-spec/SKILL.md"
        obsolete = {
            Path(".foundry/workflow/9-old.md"): install.ROOT / "workflow/1-spec.md",
            Path(".foundry/templates/old.md"): install.ROOT / "templates/spec.md",
            Path(".claude/skills/foundry-old/SKILL.md"): skill,
            Path(".agents/skills/foundry-old/SKILL.md"): skill,
            Path(".agents/skills/foundry-old/agents/openai.yaml"): install.ROOT
            / "adapters/codex-openai.yaml",
        }
        current = install.files_to_install(install.SKILL_FOLDERS)
        obsolete_contents = {path: source.read_bytes() for path, source in obsolete.items()}
        with patch.object(install, "files_to_install", return_value=current | obsolete_contents):
            code, output = self.install()
            self.assertEqual(code, 0, output)

        local_file = self.project / ".agents/skills/foundry-old/notes.md"
        local_file.write_text("project notes")
        self.git("init")
        self.git("add", ".")
        self.git("commit", "-m", "Install previous Foundry")
        edited = self.project / ".foundry/workflow/9-old.md"
        edited.write_text("local edit")
        manifest = self.project / install.MANIFEST
        previous = manifest.read_bytes()

        code, output = self.install()
        self.assertEqual(code, 1, output)
        self.assertIn(".foundry/workflow/9-old.md", output)
        self.assertEqual(edited.read_text(), "local edit")
        self.assertEqual(manifest.read_bytes(), previous)
        self.assertTrue(all((self.project / p).is_file() for p in obsolete))

        code, output = self.install("--force")
        self.assertEqual(code, 0, output)
        for path in obsolete:
            self.assertFalse((self.project / path).exists(), path)
        self.assertEqual(local_file.read_text(), "project notes")
        self.assertEqual(json.loads(manifest.read_text()), sorted(p.as_posix() for p in current))

    def test_update_renames_clean_installed_file_without_force(self):
        self.assertEqual(self.install()[0], 0)
        self.git("init")
        self.git("add", ".")
        self.git("commit", "-m", "Install Foundry")
        files = install.files_to_install(install.SKILL_FOLDERS)
        missing_template = self.project / ".foundry/templates/spec.md"
        missing_template.unlink()
        del files[missing_template.relative_to(self.project)]
        old_path = self.step.relative_to(self.project)
        new_path = old_path.with_name("1-SPEC.md")
        files[new_path] = files.pop(old_path)
        with patch.object(install, "files_to_install", return_value=files):
            code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertNotIn(old_path.name, {path.name for path in self.step.parent.iterdir()})
        self.assertTrue((self.project / new_path).is_file())
        self.assertIn("removed .foundry/workflow/1-spec.md", output)

    def test_update_without_manifest_preserves_unknown_files(self):
        self.assertEqual(self.install("--agent", "claude")[0], 0)
        manifest = self.project / install.MANIFEST
        manifest.unlink()
        unknown = self.project / ".foundry/workflow/9-old.md"
        unknown.write_text("project instructions")
        for _ in range(2):
            code, output = self.install("--force")
            self.assertEqual(code, 0, output)
            self.assertEqual(unknown.read_text(), "project instructions")
            self.assertEqual(
                json.loads(manifest.read_text()),
                sorted(p.as_posix() for p in install.files_to_install(["claude"])),
            )

    def test_first_upgrade_recognizes_obsolete_files_from_known_snapshot(self):
        self.assertEqual(self.install()[0], 0)
        manifest = self.project / install.MANIFEST
        manifest.unlink()
        (self.project / ".foundry/VERSION").write_text("0.3.0\n")
        removed = [
            ".agents/skills/foundry-build/agents/openai.yaml",
            ".agents/skills/foundry-verify/agents/openai.yaml",
        ]
        # These are the bytes shipped in the pre-manifest 0.3.0 snapshot.
        contents = b"policy:\n  allow_implicit_invocation: false\n"
        (self.project / removed[0]).write_bytes(contents)
        (self.project / removed[1]).write_bytes(contents.replace(b"\n", b"\r\n"))
        unknown = self.project / ".foundry/templates/local.md"
        unknown.write_bytes(contents)
        customized = self.project / ".foundry/templates/spec.md"
        customized.write_text("project template")
        current = install.files_to_install(install.SKILL_FOLDERS)
        for name in [*removed, customized.relative_to(self.project).as_posix()]:
            del current[Path(name)]

        with patch.object(install, "files_to_install", return_value=current):
            code, output = self.install()
            self.assertEqual(code, 1, output)
            self.assertIn(removed[0], output)
            self.assertFalse(manifest.exists())
            self.git("init")
            self.git("add", "-f", ".")
            self.git("commit", "-m", "Install pre-release Foundry")
            code, output = self.install()
            self.assertEqual(code, 0, output)

        for name in removed:
            self.assertFalse((self.project / name).exists(), name)
        self.assertEqual(unknown.read_bytes(), contents)
        self.assertEqual(customized.read_text(), "project template")
        self.assertEqual(json.loads(manifest.read_text()), sorted(p.as_posix() for p in current))

    def test_first_upgrade_preserves_obsolete_paths_for_unknown_version(self):
        self.assertEqual(self.install()[0], 0)
        manifest = self.project / install.MANIFEST
        manifest.unlink()
        (self.project / ".foundry/VERSION").write_text("99.0.0\n")
        current = install.files_to_install(install.SKILL_FOLDERS)
        del current[self.step.relative_to(self.project)]
        with patch.object(install, "files_to_install", return_value=current):
            code, output = self.install("--force")
            self.assertEqual(code, 0, output)
        self.assertTrue(self.step.is_file())
        self.assertEqual(json.loads(manifest.read_text()), sorted(p.as_posix() for p in current))

    def test_manifest_cannot_remove_paths_outside_install_scope(self):
        self.assertEqual(self.install()[0], 0)
        manifest = self.project / install.MANIFEST
        for entry in ("AGENTS.md", ".foundry/workflow/../../AGENTS.md"):
            with self.subTest(entry=entry):
                manifest.write_text(json.dumps([entry]))
                code, output = self.install("--force")
                self.assertEqual(code, 1, output)
                self.assertIn("invalid installed path", output)
                self.assertTrue((self.project / "AGENTS.md").is_file())

    def test_manifest_cannot_remove_files_through_symlinked_directories(self):
        self.assertEqual(self.install()[0], 0)
        manifest = self.project / install.MANIFEST
        entry = ".agents/skills/foundry-old/SKILL.md"
        local_skill = self.project / "local-skill"
        local_skill.mkdir()
        target = local_skill / "SKILL.md"
        target.write_text("project skill")
        (self.project / entry).parent.symlink_to(local_skill, target_is_directory=True)
        manifest.write_text(json.dumps([entry]))

        code, output = self.install("--force")
        self.assertEqual(code, 1, output)
        self.assertIn("traverses a symbolic link", output)
        self.assertEqual(target.read_text(), "project skill")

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
        code, output = self.install()
        self.assertEqual(code, 0, output)
        for skill in self.project.glob(".*/skills/foundry-*/SKILL.md"):
            with self.subTest(skill=skill.relative_to(self.project)):
                steps = re.findall(
                    r"\.foundry/workflow/[\w.-]+\.md\b",
                    skill.read_text(encoding="utf-8"),
                )
                self.assertTrue(steps, "Skill must reference a Foundry workflow file")
                for step in steps:
                    self.assertTrue((self.project / step).is_file(), step)

    def test_installed_approval_check_requires_both_approved_headers(self):
        code, output = self.install()
        self.assertEqual(code, 0, output)
        feature = self.project / "specs/001-example feature"
        feature.mkdir(parents=True)
        spec, plan = (
            (self.project / ".foundry/templates" / name).read_text(encoding="utf-8")
            for name in ("spec.md", "plan.md")
        )
        approved_spec = spec.replace("Status: draft", "Status: approved")
        approved_plan = plan.replace("Status: draft", "Status: approved")
        dated_spec = approved_spec.replace("Approval date:", "Approval date: 2026-12-28")
        dated_plan = approved_plan.replace("Approval date:", "Approval date: 2026-12-29")
        cases = (
            ("approved", approved_spec, approved_plan, ()),
            ("ordered dates", dated_spec, dated_plan, ()),
            ("same date", dated_spec, dated_plan.replace("12-29", "12-28"), ()),
            ("older undated plan", dated_spec, approved_plan, ()),
            (
                "spec approved later",
                dated_spec.replace("12-28", "12-30"),
                dated_plan,
                ("plan.md:", "after the plan", "obtain plan approval again"),
            ),
            (
                "invalid date",
                dated_spec.replace("12-28", "02-30"),
                dated_plan,
                ("spec.md:", "expected Approval date in YYYY-MM-DD format"),
            ),
            (
                "duplicate date",
                dated_spec,
                dated_plan.replace("Approval date:", "Approval date:\nApproval date:"),
                ("plan.md:", "expected at most one Approval date"),
            ),
            ("draft spec", spec, approved_plan, ("spec.md:", "found 'draft'")),
            ("draft plan", approved_spec, plan, ("plan.md:", "found 'draft'")),
            ("draft pair", spec, plan, ("spec.md:", "plan.md:")),
            ("missing plan", approved_spec, None, ("plan.md:", "could not read")),
            (
                "status only in body",
                spec.replace("Status: draft\n", "") + "\nStatus: approved\n",
                approved_plan,
                ("spec.md:", "expected exactly one Status field"),
            ),
            (
                "duplicate status",
                approved_spec,
                approved_plan.replace("Status: approved", "Status: approved\nStatus: draft"),
                ("plan.md:", "expected exactly one Status field"),
            ),
        )
        for case, spec_text, plan_text, errors in cases:
            with self.subTest(case=case):
                for filename, content in (("spec.md", spec_text), ("plan.md", plan_text)):
                    document = feature / filename
                    if content is None:
                        document.unlink(missing_ok=True)
                    else:
                        document.write_text(content, encoding="utf-8")
                result = subprocess.run(
                    [
                        sys.executable,
                        ".foundry/check_approvals.py",
                        str(feature.relative_to(self.project)),
                    ],
                    cwd=self.project,
                    capture_output=True,
                    check=False,
                    text=True,
                )
                self.assertEqual(result.returncode, 1 if errors else 0, result.stderr)
                for error in errors:
                    self.assertIn(error, result.stderr)
                if not errors:
                    self.assertIn("Spec and plan are approved", result.stdout)

    def test_update_adds_approval_check_to_existing_manifest(self):
        previous = install.files_to_install(install.SKILL_FOLDERS)
        del previous[Path(".foundry/check_approvals.py")]
        with patch.object(install, "files_to_install", return_value=previous):
            self.assertEqual(self.install()[0], 0)

        code, output = self.install()
        self.assertEqual(code, 0, output)
        self.assertTrue((self.project / ".foundry/check_approvals.py").is_file())
        self.assertIn(
            ".foundry/check_approvals.py",
            json.loads((self.project / install.MANIFEST).read_text()),
        )

    def test_installed_candidate_tracks_git_changes_without_review_bookkeeping(self):
        self.git("init")
        previous = install.files_to_install(install.SKILL_FOLDERS)
        del previous[Path(".foundry/candidate.py")]
        with patch.object(install, "files_to_install", return_value=previous):
            self.assertEqual(self.install()[0], 0)
        self.assertEqual(self.install()[0], 0)
        self.assertIn(
            ".foundry/candidate.py",
            json.loads((self.project / install.MANIFEST).read_text()),
        )
        feature = Path("specs/a4f8-feature with spaces")
        (self.project / feature).mkdir(parents=True)
        plan = feature / "plan.md"
        report = feature / "verification.md"
        implementation = self.project / "app.py"
        implementation.write_text("original\n", encoding="utf-8")
        (self.project / plan).write_text("original plan\n", encoding="utf-8")
        self.git("add", ".")
        self.git("add", "-f", str(plan))
        self.git("commit", "-m", "baseline")

        def candidate():
            result = subprocess.run(
                [sys.executable, ".foundry/candidate.py", str(feature)],
                cwd=self.project,
                capture_output=True,
                check=True,
                text=True,
            )
            self.assertRegex(result.stdout, r"^[a-f0-9]{40,64} [a-f0-9]{64}\n$")
            return result.stdout

        original = candidate()
        (self.project / plan).write_text("pending round\n", encoding="utf-8")
        (self.project / report).write_text("review report\n", encoding="utf-8")
        self.git("add", "-f", str(plan))
        self.assertEqual(candidate(), original)

        implementation.write_text("new implementation\n", encoding="utf-8")
        unstaged = candidate()
        self.assertNotEqual(unstaged, original)
        self.git("add", "--", "app.py")
        staged = candidate()
        self.assertNotEqual(staged, unstaged)
        implementation.write_text("original\n", encoding="utf-8")
        self.assertNotEqual(candidate(), original)

        untracked = self.project / "new file.bin"
        untracked.write_bytes(b"\0\x01")
        first = candidate()
        untracked.write_bytes(b"\0\x02")
        second = candidate()
        self.assertNotEqual(first, second)
        untracked.rename(self.project / "renamed file.bin")
        self.assertNotEqual(candidate(), second)
        self.git("commit", "-m", "another candidate")
        self.assertNotEqual(candidate().split()[0], original.split()[0])


if __name__ == "__main__":
    unittest.main()
