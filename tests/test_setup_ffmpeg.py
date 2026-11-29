import hashlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import setup_ffmpeg
from setup_ffmpeg import _safe_extract


class SetupFfmpegTests(unittest.TestCase):
    def test_safe_extract_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            archive = root / "malicious.zip"
            with zipfile.ZipFile(archive, "w") as zip_file:
                zip_file.writestr("../escape.txt", "blocked")

            with zipfile.ZipFile(archive) as zip_file:
                with self.assertRaises(ValueError):
                    _safe_extract(zip_file, root / "extract")

            self.assertFalse((root.parent / "escape.txt").exists())

    def test_installer_downloads_and_stages_only_verified_binaries(self):
        result, files = self._simulate_download(checksum_matches=True)

        self.assertTrue(result)
        self.assertEqual(files, {"bin/ffmpeg.exe": b"ffmpeg", "bin/ffprobe.exe": b"ffprobe"})

    def test_installer_rejects_checksum_mismatch_without_creating_bin(self):
        result, files = self._simulate_download(checksum_matches=False)

        self.assertFalse(result)
        self.assertEqual(files, {})

    def test_installer_replaces_an_incomplete_pair(self):
        result, files = self._simulate_download(checksum_matches=True, existing_ffmpeg=True)

        self.assertTrue(result)
        self.assertEqual(files, {"bin/ffmpeg.exe": b"ffmpeg", "bin/ffprobe.exe": b"ffprobe"})

    def test_existing_portable_pair_is_kept_without_a_download(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            ffmpeg = folder / "ffmpeg.exe"
            ffprobe = folder / "ffprobe.exe"
            ffmpeg.write_bytes(b"existing ffmpeg")
            ffprobe.write_bytes(b"existing ffprobe")

            with (
                patch.object(setup_ffmpeg, "FFMPEG_BIN", ffmpeg),
                patch.object(setup_ffmpeg, "FFPROBE_BIN", ffprobe),
                patch.object(setup_ffmpeg, "setup_ffmpeg_path"),
                patch.object(setup_ffmpeg, "download_ffmpeg") as download,
            ):
                self.assertEqual(setup_ffmpeg.ensure_ffmpeg(), str(folder))
                download.assert_not_called()

            self.assertEqual(ffmpeg.read_bytes(), b"existing ffmpeg")
            self.assertEqual(ffprobe.read_bytes(), b"existing ffprobe")

    def _simulate_download(self, *, checksum_matches, existing_ffmpeg=False):
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as archive:
            archive.writestr("ffmpeg-release/bin/ffmpeg.exe", b"ffmpeg")
            archive.writestr("ffmpeg-release/bin/ffprobe.exe", b"ffprobe")
            archive.writestr("ffmpeg-release/bin/ffplay.exe", b"extra")
        zip_data = zip_buffer.getvalue()
        checksum_source = zip_data if checksum_matches else b"different download"
        checksum = hashlib.sha256(checksum_source).hexdigest()
        checksum_list = f"{checksum}  {setup_ffmpeg.ARCHIVE_NAME}\n".encode("ascii")

        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            bin_folder = folder / "bin"
            if existing_ffmpeg:
                bin_folder.mkdir()
                (bin_folder / "ffmpeg.exe").write_bytes(b"previous ffmpeg")
            with (
                patch.object(setup_ffmpeg, "os", SimpleNamespace(name="nt")),
                patch.object(setup_ffmpeg, "FFMPEG_DIR", folder),
                patch.object(setup_ffmpeg, "FFMPEG_BIN", folder / "bin" / "ffmpeg.exe"),
                patch.object(setup_ffmpeg, "FFPROBE_BIN", folder / "bin" / "ffprobe.exe"),
                patch.object(setup_ffmpeg.shutil, "which", return_value=None),
                patch.object(
                    setup_ffmpeg.urllib.request,
                    "urlopen",
                    side_effect=[io.BytesIO(checksum_list), io.BytesIO(zip_data)],
                ),
            ):
                result = setup_ffmpeg.download_ffmpeg()
                files = {
                    path.relative_to(folder).as_posix(): path.read_bytes()
                    for path in bin_folder.iterdir()
                } if bin_folder.exists() else {}
            self.assertEqual(list(folder.glob("download-*")), [])
            return result, files


if __name__ == "__main__":
    unittest.main()
