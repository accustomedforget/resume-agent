import asyncio
import importlib
import inspect
import sys
import types
import unittest
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def import_main_with_stubbed_agent():
    sys.modules.pop("main", None)

    config = types.ModuleType("config")
    agent_with_file = types.ModuleType("agent_with_file")
    agent_with_file.chat_with_tools = lambda *args, **kwargs: ("ok", [])

    sys.modules["config"] = config
    sys.modules["agent_with_file"] = agent_with_file

    return importlib.import_module("main")


class HealthEndpointTests(unittest.TestCase):
    def test_health_endpoint_does_not_use_sync_threadpool(self):
        main = import_main_with_stubbed_agent()

        self.assertTrue(inspect.iscoroutinefunction(main.health))
        self.assertEqual(asyncio.run(main.health()), {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
