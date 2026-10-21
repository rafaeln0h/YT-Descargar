import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app_playlist import app, parse_entries
from ymd.public_discovery import discover_music, explore_music, public_music_playlist
from ymd.synced_lyrics import lookup_music_lyrics, read_lrc, write_lrc
from ymd.youtube_data import public_details, public_playlist_items


class FakeMusic:
    def search(self, query, filter, limit):
        return [
            {"resultType": "song", "videoId": "abcdefghijk", "title": "Canción", "artists": [{"name": "Artista"}]},
            {"resultType": "album", "browseId": "MPREalbum", "title": "Álbum"},
        ]

    def get_album(self, browse_id):
        return {"audioPlaylistId": "OLAK5uy_album"}

    def get_watch_playlist(self, videoId, limit):
        return {"tracks": [{"videoId": videoId}], "lyrics": "MPLYlyrics"}

    def get_lyrics(self, browse_id, timestamps):
        return {"hasTimestamps": True, "lyrics": [SimpleNamespace(start_time=1230, text="Primera")], "source": "Proveedor"}

    def get_playlist(self, playlist_id, limit):
        return {"title": "Lista", "tracks": [{"videoId": "abcdefghijk", "title": "Canción", "artists": [{"name": "Artista"}]}]}

    def get_explore(self):
        return {"trending": {"items": [{"videoId": "abcdefghijk", "title": "Canción"}]}}


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"items": [{"snippet": {"title": "Video", "channelId": "UCchannel"}, "statistics": {"viewCount": "12"}, "contentDetails": {"duration": "PT2M"}}]}


class PublicApiTests(unittest.TestCase):
    def test_public_music_search_normalizes_and_limits_results(self):
        result = discover_music("Consulta", category="songs", client=FakeMusic())
        self.assertEqual(result["items"][0]["url"], "https://music.youtube.com/watch?v=abcdefghijk")
        album = discover_music("Consulta", category="albums", client=FakeMusic())
        self.assertEqual(album["items"][1]["url"], "https://music.youtube.com/playlist?list=OLAK5uy_album")
        with self.assertRaises(ValueError):
            discover_music("Consulta", category="invalid", client=FakeMusic())

    def test_album_lookup_failure_preserves_other_search_results(self):
        music = FakeMusic()
        music.get_album = lambda _browse_id: (_ for _ in ()).throw(ValueError("unavailable"))
        result = discover_music("Consulta", category="albums", client=music)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["items"][0]["type"], "song")

    def test_official_api_is_optional_and_filters_the_output(self):
        self.assertEqual(public_details("video", "abcdefghijk", key="")["status"], "disabled")
        with self.assertRaises(ValueError):
            public_details("video", "bad", key="key")
        fake = SimpleNamespace(get=lambda *args, **kwargs: FakeResponse())
        result = public_details("video", "abcdefghijk", key="key", session=fake)
        self.assertEqual(result["item"]["views"], "12")
        self.assertNotIn("key", result["item"])

    def test_timed_lyrics_roundtrip(self):
        result = lookup_music_lyrics("abcdefghijk", client=FakeMusic())
        self.assertEqual(result["text"], "Primera")
        with tempfile.TemporaryDirectory() as directory:
            media = Path(directory) / "track.mp3"
            self.assertTrue(write_lrc(media, result["lines"]))
            self.assertFalse(write_lrc(media, result["lines"]))
            self.assertEqual(read_lrc(media), [{"start_ms": 1230, "text": "Primera"}])

    def test_large_playlist_and_public_music_fallback(self):
        entries = [{"id": f"{index:011d}", "title": str(index)} for index in range(250)]
        self.assertEqual(len(parse_entries(entries, limit=300)), 250)
        result = public_music_playlist("OLAK5uy_abc", client=FakeMusic())
        self.assertEqual(result["items"][0]["playlist_index"], 1)
        self.assertEqual(explore_music("trending", client=FakeMusic())["items"][0]["title"], "Canción")

    def test_official_playlist_uses_page_tokens(self):
        pages = [
            {"items": [{"snippet": {"title": "Uno", "resourceId": {"videoId": "abcdefghijk"}}}], "nextPageToken": "more"},
            {"items": [{"snippet": {"title": "Dos", "resourceId": {"videoId": "lmnopqrstuv"}}}]},
        ]
        def fetch(_url, *, params, timeout):
            self.assertEqual(timeout, 10)
            self.assertEqual(params.get("pageToken", ""), "more" if len(pages) == 1 else "")
            return SimpleNamespace(raise_for_status=lambda: None, json=lambda: pages.pop(0))
        result = public_playlist_items("PLabcdefghijk", key="key", session=SimpleNamespace(get=fetch))
        self.assertEqual(len(result["items"]), 2)

    def test_http_validation_does_not_call_providers(self):
        with app.test_client() as client:
            self.assertEqual(client.get("/api/discovery/music?q=x&category=invalid").status_code, 400)
            with patch.dict("os.environ", {}, clear=True):
                self.assertEqual(client.get("/api/youtube/public?type=video&id=bad").json["status"], "disabled")
                self.assertFalse(client.get("/api/system/capabilities").json["features"]["youtube_data_api"])
            page = client.get("/")
            self.assertEqual(page.status_code, 200)
            self.assertIn(b"musicDiscoveryQuery", page.data)
            self.assertIn(b"playerSpeed", page.data)


if __name__ == "__main__":
    unittest.main()
