"""Regression tests for the dated evidence index guard."""
import pathlib
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "check_sitemap.sh"
EVIDENCE = "evidence/2026-12-02"


class CheckSitemapTests(unittest.TestCase):
    def run_guard(self, missing=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            folder = root / EVIDENCE
            folder.mkdir(parents=True)
            (folder / "MANIFEST.txt").touch()
            for filename in ("README.md", "SITEMAP.md"):
                text = f"See {EVIDENCE}/MANIFEST.txt for details.\n"
                if filename != missing:
                    text += f"| [Evidence]({EVIDENCE}/) | Results |\n"
                (root / filename).write_text(text, encoding="utf-8")
            return subprocess.run(
                ["sh", str(SCRIPT)], cwd=root, capture_output=True, text=True
            )

    def test_both_indexes_link_to_folder(self):
        result = self.run_guard()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("checked 1 dated evidence folders", result.stdout)

    def test_readme_prose_is_not_a_link(self):
        result = self.run_guard(missing="README.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"MISSING from README.md: {EVIDENCE}/", result.stdout)

    def test_sitemap_prose_is_not_a_link(self):
        result = self.run_guard(missing="SITEMAP.md")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"MISSING from SITEMAP.md: {EVIDENCE}/", result.stdout)


if __name__ == "__main__":
    unittest.main()
