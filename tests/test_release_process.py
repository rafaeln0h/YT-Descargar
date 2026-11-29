import unittest
from pathlib import Path

from ymd.version import RELEASE_TAG

ROOT = Path(__file__).resolve().parents[1]


class ReleaseProcessTests(unittest.TestCase):
    def test_release_workflow_runs_same_core_validation_as_ci(self):
        for name in ("tests.yml", "release.yml"):
            with self.subTest(workflow=name):
                workflow = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
                self.assertIn("python -m pytest", workflow)
                self.assertIn("python -m compileall app_playlist.py setup_ffmpeg.py ymd", workflow)
                self.assertIn("ruff check app_playlist.py setup_ffmpeg.py ymd tests", workflow)

    def test_release_notes_exist_for_current_release_tag(self):
        notes = ROOT / "docs" / "releases" / f"{RELEASE_TAG}.md"

        self.assertTrue(notes.is_file())


if __name__ == "__main__":
    unittest.main()
