import importlib
import os
import sys
import unittest
from pathlib import Path

from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_PATH = str(PROJECT_ROOT / "src")
if SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)


def load_main_with_cors(origins: str | None):
    os.environ["DEEPSEEK_API_KEY"] = "test-key"
    os.environ["DEEPSEEK_BASE_URL"] = "https://api.deepseek.com"
    os.environ["DEEPSEEK_MODEL"] = "deepseek-chat"
    if origins is None:
        os.environ.pop("CORS_ALLOWED_ORIGINS", None)
    else:
        os.environ["CORS_ALLOWED_ORIGINS"] = origins

    sys.modules.pop("main", None)
    return importlib.import_module("main")


def cors_preflight(client: TestClient, origin: str):
    return client.options(
        "/analyze",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )


class CorsConfigurationTest(unittest.TestCase):
    def tearDown(self) -> None:
        os.environ.pop("CORS_ALLOWED_ORIGINS", None)
        sys.modules.pop("main", None)

    def test_unknown_origins_are_rejected_by_default(self) -> None:
        main = load_main_with_cors(None)
        client = TestClient(main.app)

        response = cors_preflight(client, "https://evil.example")

        self.assertEqual(response.status_code, 400)
        self.assertIsNone(response.headers.get("access-control-allow-origin"))
        self.assertNotEqual(
            response.headers.get("access-control-allow-credentials"),
            "true",
        )

    def test_configured_origins_are_allowed(self) -> None:
        main = load_main_with_cors("https://resume.example, http://localhost:3000")
        client = TestClient(main.app)

        allowed = cors_preflight(client, "https://resume.example")
        denied = cors_preflight(client, "https://evil.example")

        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(
            allowed.headers.get("access-control-allow-origin"),
            "https://resume.example",
        )
        self.assertEqual(denied.status_code, 400)
        self.assertIsNone(denied.headers.get("access-control-allow-origin"))


if __name__ == "__main__":
    unittest.main()
