import io
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts.check import ROOT, ROUTE, ROUTER, validate, violations
from scripts.install import SOURCE, install


class LibraryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve()
        output = redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def test_preview_and_repeat(self):
        install(self.project, ["qa-flow"], preview=True)
        self.assertEqual(list(self.project.iterdir()), [])
        for _ in range(2):
            install(self.project, ["qa-flow"], copy=True)
        for name in [".agents", ".claude"]:
            directory = self.project / name / "skills"
            self.assertEqual(list(directory.iterdir()), [directory / "qa-flow"])
            skill = Path("qa-flow/SKILL.md")
            self.assertEqual((directory / skill).read_bytes(), (SOURCE / skill).read_bytes())

    def test_router_covers_installed_skills(self):
        install(self.project, [], copy=True)
        expected = {p.parent.name for p in SOURCE.glob("*/SKILL.md")}
        for folder in (".agents", ".claude"):
            directory = self.project / folder / "skills"
            router = (directory / "stampede/SKILL.md").read_text()
            routes = ROUTE.findall(router)
            self.assertCountEqual(routes, expected - {"stampede"})
            for name in routes:
                self.assertTrue((directory / name / "SKILL.md").is_file())

    def test_router_rejects_missing_duplicate_unknown_and_recursive_routes(self):
        skill = "skills/qa-flow/SKILL.md"
        row = "| Test a user journey | `qa-flow` |\n"
        header = "---\nname: stampede\ndescription: 'Choose a workflow.'\n---\n\n# Router\n"
        files = {"README.md": f"[Router]({ROUTER}) [QA]({skill})",
                 skill: (ROOT / skill).read_text(), ROUTER: header + row}
        self.assertEqual(list(validate(files)), [])
        for rows in ("", row * 2, row + "| Unknown | `missing` |", row + "| Loop | `stampede` |"):
            files[ROUTER] = header + rows
            self.assertTrue(any("route" in problem for problem in validate(files)))

    def test_router_subset_then_full_install(self):
        subset = ["stampede", "review-pr", "qa-flow"]
        for copy in (False, True):
            with self.subTest(copy=copy):
                target = self.project / ("copies" if copy else "links")
                target.mkdir()
                try:
                    install(target, subset, copy=copy)
                except PermissionError:
                    if copy:
                        raise
                    self.skipTest("Symlinks unavailable")
                for folder in (".agents", ".claude"):
                    directory = target / folder / "skills"
                    self.assertCountEqual([p.name for p in directory.iterdir()], subset)
                    self.assertFalse((directory / "evaluate-issue/SKILL.md").exists())
                install(target, [], copy=copy)
                for folder in (".agents", ".claude"):
                    skill = target / folder / "skills/evaluate-issue"
                    self.assertTrue((skill / "SKILL.md").is_file())
                    self.assertEqual(skill.is_symlink(), not copy)

    def test_conflict_prevents_partial_install(self):
        path = self.project / ".claude/skills/qa-flow/SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_text("local edits")
        with self.assertRaises(ValueError):
            install(self.project, ["review-pr", "qa-flow"], copy=True)
        self.assertEqual(path.read_text(), "local edits")
        self.assertFalse((self.project / ".agents").exists())

    def test_unknown_name(self):
        with self.assertRaises(ValueError):
            install(self.project, ["../other"])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_links(self):
        try:
            install(self.project, ["qa-flow"])
        except PermissionError:
            self.skipTest("Symlinks unavailable")
        install(self.project, ["qa-flow"])
        dest = self.project / ".agents/skills/qa-flow"
        self.assertTrue(dest.is_symlink())
        self.assertEqual(dest.resolve(), SOURCE / "qa-flow")

    def test_authorship_and_punctuation(self):
        for tag in ("Co-Authored-By: {}".format("Claude Code"), "Generated with {}".format("Codex"),
                    "[{}]".format("ai"), "\U0001f916", "Signed-off-by: {}".format("Copilot")):
            self.assertTrue(list(violations("commit", "subject\n\n" + tag)))
        for code in (59, 183, 8211, 8212, 8226, 8901):
            self.assertTrue(list(violations("text", "a" + chr(code) + "b")))
        self.assertFalse(list(violations("docs", "Configure [Codex](url) and Claude Code.")))
        self.assertFalse(list(violations("commit", "Co-Authored-By: Ana <ana@example.org>")))

    def test_catalog(self):
        entry = "skills/qa-flow/SKILL.md"
        skill = (ROOT / entry).read_text()
        files = {"README.md": f"[QA]({entry})", entry: skill}
        self.assertEqual(list(validate(files)), [])
        self.assertTrue(list(validate({entry: skill})))
        files[entry] = skill.replace("name: qa-flow", "name: other")
        self.assertTrue(list(validate(files)))
        del files[entry]
        self.assertTrue(list(validate(files)))

    def test_real_commit_hook_reads_index(self):
        def git(*args, success=True):
            result = subprocess.run(
                ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "-c", "commit.gpgSign=false", "-c", "core.hooksPath=.githooks", *args],
                cwd=self.project, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode == 0, success, result.stderr)
            return result.stderr

        git("init", "-q")
        for folder in ("scripts", ".githooks", "skills/qa-flow"):
            shutil.copytree(ROOT / folder, self.project / folder)
        readme = self.project / "README.md"
        clean = "[QA](skills/qa-flow/SKILL.md)\n"
        readme.write_text(clean + chr(59))
        git("add", ".")
        readme.write_text(clean)
        self.assertIn("punctuation", git("commit", "-m", "test", success=False))
        git("add", "README.md")
        bad = "test\n\nGenerated " + "with Claude Code"
        self.assertIn("attribution", git("commit", "-m", bad, success=False))
        readme.write_text(clean + chr(59))
        git("commit", "-m", "test: check staged content")
