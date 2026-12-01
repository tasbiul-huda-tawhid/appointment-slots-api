import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from api import Handler

EXPECTED_IDS = [f"slot-0{i}" for i in range(1, 8)]


class ApiContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def get(self, path):
        try:
            response = urlopen(self.base + path, timeout=3)
        except HTTPError as error:
            response = error
        with response:
            self.assertEqual(response.headers.get_content_type(), "application/json")
            return response.code, json.load(response)

    def test_legacy_contract_returns_all_seven_in_order(self):
        status, slots = self.get("/slots")
        self.assertEqual(status, 200)
        self.assertIsInstance(slots, list)
        self.assertEqual([slot["id"] for slot in slots], EXPECTED_IDS)
        self.assertEqual(slots[0], {"id": "slot-01", "starts_at": "2030-01-15T09:00:00Z"})
        self.assertTrue(all(set(slot) == {"id", "starts_at"} for slot in slots))

    def test_pagination_defaults_and_next_offsets(self):
        status, first = self.get("/v2/slots")
        self.assertEqual(status, 200)
        self.assertEqual(len(first["items"]), 3)
        self.assertEqual(first["next_offset"], 3)

    def test_all_pages_reconstruct_legacy_sequence(self):
        pages, items = [], []
        for offset, expected_next in [(0, 3), (3, 6), (6, None)]:
            status, page = self.get(f"/v2/slots?limit=3&offset={offset}")
            self.assertEqual(status, 200)
            self.assertEqual(page["next_offset"], expected_next)
            pages.append(len(page["items"]))
            items.extend(page["items"])
        self.assertEqual(pages, [3, 3, 1])
        self.assertEqual([slot["id"] for slot in items], EXPECTED_IDS)
        self.assertEqual(items, self.get("/slots")[1])

    def test_offset_at_end_returns_empty_page(self):
        self.assertEqual(self.get("/v2/slots?offset=7"), (200, {"items": [], "next_offset": None}))

    def test_invalid_parameters_return_json_error(self):
        for query in ("limit=0", "limit=51", "offset=-1", "offset=8", "limit=", "limit=x", "limit=1&limit=2", "page=2"):
            with self.subTest(query=query):
                status, payload = self.get("/v2/slots?" + query)
                self.assertEqual(status, 400)
                self.assertIsInstance(payload["error"], str)

    def test_unknown_route_returns_404(self):
        self.assertEqual(self.get("/missing"), (404, {"error": "route not found"}))


if __name__ == "__main__":
    unittest.main()
