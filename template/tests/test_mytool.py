import json
import os
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(__file__), "..", "mytool")


class Verbs(unittest.TestCase):
    def run_tool(self, *arguments):
        env = dict(os.environ, HOME=self.home, XDG_CONFIG_HOME=os.path.join(self.home, ".config"),
                   PATH=self.path)
        env.pop("MYTOOL_CONFIG", None)
        env.pop("MYTOOL_HOME", None)
        return subprocess.run([sys.executable, TOOL, *arguments], capture_output=True, text=True, env=env)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = folder.name
        # a temporary HOME does not isolate systemctl: without this fake, a test could disable your running units
        fake = os.path.join(self.home, "fake-bin", "systemctl")
        os.makedirs(os.path.dirname(fake))
        with open(fake, "w") as f:
            f.write("#!/bin/sh\nexit 0\n")
        os.chmod(fake, 0o755)
        self.path = os.path.dirname(fake) + os.pathsep + os.environ["PATH"]

    def test_install_never_overwrites_the_config(self):
        self.run_tool("install")
        path = self.run_tool("config", "--path").stdout.strip()
        with open(path, "w") as f:
            f.write('greeting = "mine"\n')
        self.run_tool("install")
        self.assertEqual(self.run_tool("hello").stdout.strip(), "mine")

    def test_doctor_json(self):
        done = self.run_tool("doctor", "--json")
        self.assertEqual(done.returncode, 0)
        self.assertIn("config", [r["name"] for r in json.loads(done.stdout)])


if __name__ == "__main__":
    unittest.main()
