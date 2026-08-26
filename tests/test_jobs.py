import unittest

from ymd.jobs import (
    active_download_count,
    batch_signature,
    find_active_duplicate_queue,
    has_active_work,
    public_batch_job,
    sorted_queue_items,
    update_queue_state,
)


def normalize(value):
    return str(value or "").strip().lower().rstrip("/")


class JobHelperTests(unittest.TestCase):
    def test_active_queue_helpers_count_and_sort_without_mutating(self):
        queues = [
            {"queue_id": 1, "status": "completado"},
            {"queue_id": 3, "status": "descargando"},
            {"queue_id": 2, "status": "pausado"},
        ]

        self.assertEqual(active_download_count(queues), 2)
        self.assertEqual([item["queue_id"] for item in sorted_queue_items(queues)], [3, 2, 1])
        self.assertEqual([item["queue_id"] for item in queues], [1, 3, 2])

    def test_duplicate_detection_uses_type_status_and_normalized_url(self):
        queues = [
            {"queue_id": 1, "type": "single", "status": "completado", "source_url": "https://example.test/a"},
            {"queue_id": 2, "type": "playlist", "status": "descargando", "source_url": "https://example.test/a/"},
            {"queue_id": 3, "type": "single", "status": "descargando", "source_url": "https://example.test/b"},
        ]

        self.assertEqual(
            find_active_duplicate_queue(queues, "playlist", "https://example.test/a", normalize),
            2,
        )
        self.assertIsNone(find_active_duplicate_queue(queues, "single", "https://example.test/a", normalize))

    def test_update_queue_state_returns_updated_queue(self):
        queues = {7: {"queue_id": 7, "status": "iniciando"}}

        updated = update_queue_state(queues, 7, {"status": "descargando"})

        self.assertEqual(updated["status"], "descargando")
        self.assertEqual(queues[7]["status"], "descargando")
        self.assertIsNone(update_queue_state(queues, 8, {"status": "error"}))

    def test_batch_projection_hides_payload_and_preserves_source(self):
        job = {
            "job_id": "abc",
            "kind": "playlist",
            "payload": {"url": "https://music.youtube.com/playlist?list=abc"},
        }

        public = public_batch_job(job)

        self.assertNotIn("payload", public)
        self.assertEqual(public["source_url"], "https://music.youtube.com/playlist?list=abc")
        self.assertEqual(public["type"], "playlist")

    def test_batch_signature_and_active_work_share_contracts(self):
        payload = {"url": " https://example.test/a/ "}

        self.assertEqual(batch_signature("single", payload, normalize), "single|https://example.test/a")
        self.assertTrue(has_active_work([], [{"status": "pending"}]))
        self.assertTrue(has_active_work([{"status": "analizando"}], []))
        self.assertFalse(has_active_work([{"status": "completado"}], [{"status": "completed"}]))


if __name__ == "__main__":
    unittest.main()
