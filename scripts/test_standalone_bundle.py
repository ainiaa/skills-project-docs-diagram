"""Check the public install layout and its absence of Project Docs business code."""

import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/project-docs-diagram"


class StandaloneBundleTest(unittest.TestCase):
    def test_public_bundle_runs_without_a_suite_checkout(self):
        self.assertTrue((SKILL / "SKILL.md").is_file())
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build_skill.py"), "--check"],
                                    cwd=directory, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            module_dir = SKILL / ".bundle/scripts"
            self.assertFalse(any(module_dir.glob("lifecycle_*")))
            self.assertFalse(any(module_dir.glob("product_*")))
            result = subprocess.run([sys.executable, "-I", "-c",
                                     "import sys; sys.path.insert(0, sys.argv[1]); "
                                     "from render_native_diagram import main; main(['--help'])",
                                     str(module_dir)], cwd=directory, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--render-receipt", result.stdout)

    def test_installed_markdown_links_resolve(self):
        for path in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                target = link.split("#", 1)[0]
                if target and not target.startswith(("http://", "https://")):
                    self.assertTrue((path.parent / target).is_file(), (path, link))
