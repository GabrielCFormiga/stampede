import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts.install import SOURCE, install


class DiagnosticTests(unittest.TestCase):
    def test_diagnose_reports_both_folders_without_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with redirect_stdout(io.StringIO()):
                install(root, ["review-pr"], copy=True)
            override = root / ".claude/skills/review-pr/SKILL.md"
            override.write_text("local")
            result = subprocess.run(
                [sys.executable, str(SOURCE.parent / "scripts/install.py"), str(root),
                 "review-pr", "close-worktree", "--diagnose"],
                text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("matching copy", result.stdout)
            self.assertIn("different", result.stdout)
            self.assertEqual(result.stdout.count("missing"), 2)
            self.assertEqual(override.read_text(), "local")
            self.assertFalse((root / ".agents/skills/close-worktree").exists())

    def test_diagnose_distinguishes_links_to_another_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with redirect_stdout(io.StringIO()):
                try:
                    install(root, ["close-worktree"])
                except PermissionError:
                    self.skipTest("Symlinks unavailable")
            link = root / ".claude/skills/close-worktree"
            link.unlink()
            link.symlink_to(SOURCE / "review-pr", target_is_directory=True)
            output = io.StringIO()
            with redirect_stdout(output):
                install(root, ["close-worktree"], diagnose=True)
            self.assertIn("linked", output.getvalue())
            self.assertIn("different", output.getvalue())
            self.assertEqual(link.resolve(), SOURCE / "review-pr")
