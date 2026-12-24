"""Проверки запущенного приложения. Достаточно стандартной библиотеки Python."""

import json
import os
import unittest
from urllib.request import urlopen

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")


class PodscopeTests(unittest.TestCase):
    def get(self, path):
        with urlopen(BASE_URL + path, timeout=5) as response:
            self.assertEqual(response.status, 200)
            return response.headers, response.read()

    def test_page(self):
        headers, page = self.get("/")
        self.assertEqual(headers.get_content_type(), "text/html")
        self.assertIn(b"Podscope", page)
        for file in ("app.js", "style.css", "logo.svg", "stack.svg"):
            with self.subTest(file=file):
                path = "/static/" + file
                self.assertIn(path.encode(), page)
                self.assertTrue(self.get(path)[1])

    def test_probes(self):
        for path, status in (("/healthz", "ok"), ("/readyz", "ready")):
            with self.subTest(path=path):
                self.assertEqual(json.loads(self.get(path)[1]), {"status": status})

    def test_instance(self):
        headers, body = self.get("/api/info")
        self.assertEqual(headers["Cache-Control"], "no-store")
        data = json.loads(body)
        self.assertIn(data["runtime"], ("Docker", "Local", "Kubernetes"))
        self.assertTrue(data["instance"])
        self.assertTrue(data["version"])
        self.assertGreaterEqual(data["uptime_seconds"], 0)
        if data["runtime"] == "Kubernetes":
            self.assertEqual(data["instance"], data["pod_name"])
            for key in ("node_name", "pod_ip", "namespace"):
                self.assertTrue(data[key], key)
        else:
            self.assertIsNone(data["pod_name"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
