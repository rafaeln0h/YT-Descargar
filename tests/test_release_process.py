import unittest
from pathlib import Path

from ymd.version import RELEASE_TAG

ROOT = Path(__file__).resolve().parents[1]


class ReleaseProcessTests(unittest.TestCase):
    def test_release_workflow_runs_same_core_validation_as_ci(self):
        workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")

        self.assertIn("python -m unittest discover -s tests -v", workflow)
        self.assertIn("python -m compileall app_playlist.py ymd", workflow)
        self.assertIn("ruff check app_playlist.py ymd tests", workflow)

    def test_release_notes_exist_for_current_release_tag(self):
        notes = ROOT / "docs" / "releases" / f"{RELEASE_TAG}.md"

        self.assertTrue(notes.is_file())


if __name__ == "__main__":
    unittest.main()
