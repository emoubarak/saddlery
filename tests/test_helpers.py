import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))

import approvals  # noqa: E402
import engine  # noqa: E402
import notify  # noqa: E402

ECHO = [sys.executable, "-c", "import sys; print(sys.stdin.read().upper())"]


class Helpers(unittest.TestCase):
    def test_no_engine_is_an_error_never_a_default(self):
        with self.assertRaises(engine.EngineError):
            engine.ask({}, "hello")

    def test_command_engine_reads_stdin_or_an_argument(self):
        self.assertEqual(engine.ask({"type": "command", "command": ECHO}, "hello"), "HELLO")
        inline = [sys.executable, "-c", "import sys; print(sys.argv[1])", "{prompt}"]
        self.assertEqual(engine.ask({"type": "command", "command": inline}, "a b"), "a b")

    def test_notify_without_a_command_does_nothing(self):
        self.assertFalse(notify.notify(None, "t", "title"))
        self.assertTrue(notify.notify(ECHO, "t", "title"))

    def test_approvals_queue_once_and_expire(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Path(folder) / "a.json"
            approvals.add(store, "k", "one")
            approvals.add(store, "k", "again")
            approvals.add(store, "old", "late", expires_in=-1)
            self.assertEqual([i["title"] for i in approvals.items(store)], ["one"])
            self.assertFalse(approvals.decide(store, "old", "approve"))


if __name__ == "__main__":
    unittest.main()
