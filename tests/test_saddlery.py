"""Installer and checker against a throwaway HOME, a local git repository as the published tool, a fake systemctl."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SADDLERY = ROOT / "bin" / "saddlery"
CHECK = ROOT / "bin" / "convention-check"


class Sandbox(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.home = self.base / "home"
        fake = self.base / "fake"
        fake.mkdir()
        self.calls = self.base / "systemctl.log"
        for name, body in (("systemctl", f'echo "$@" >> "{self.calls}"'), ("tailscale", "echo 100.64.0.9")):
            (fake / name).write_text(f"#!/bin/sh\n{body}\n")
            (fake / name).chmod(0o755)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("XDG_", "SADDLERY_", "GIT_"))}
        self.env.update(HOME=str(self.home), PATH=f"{fake}{os.pathsep}{os.environ['PATH']}", GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.org",
                        GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.org")
        self.env.pop("MYTOOL_CONFIG", None)
        self.home.mkdir()
        self.upstream = self.base / "upstream"
        shutil.copytree(ROOT / "template", self.upstream, ignore=shutil.ignore_patterns("__pycache__"))
        self.git("init", "-q", "-b", "main")
        self.publish("first")
        self.clone = self.home / ".local/share/saddlery/mytool"
        self.config = self.home / ".config/mytool/config.toml"

    def git(self, *args, repo=None):
        return subprocess.run(["git", "-C", str(repo or self.upstream), *args], check=True, capture_output=True,
                              text=True, env=self.env).stdout

    def publish(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def edit_tool(self, old, new):
        path = self.upstream / "mytool"
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new))

    def run_cmd(self, program, *args):
        return subprocess.run([sys.executable, str(program), *args], capture_output=True, text=True, env=self.env,
                              timeout=120)

    def yard(self, *args, code=0):
        done = self.run_cmd(SADDLERY, *args)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def add(self):
        return self.yard("add", "mytool", "--url", str(self.upstream))


class Installer(Sandbox):
    def test_add_links_command_and_skill_then_remove_keeps_the_config(self):
        self.add()
        self.assertTrue((self.home / ".local/bin/mytool").is_symlink())
        self.assertTrue((self.home / ".agents/skills/mytool/SKILL.md").exists())
        self.assertIn("No failure", self.yard("doctor"))
        self.yard("add", "mytool", "--url", str(self.upstream), code=1)
        self.yard("remove", "mytool")
        self.assertFalse((self.home / ".local/bin/mytool").is_symlink())
        self.assertTrue(self.config.exists() and self.clone.exists())

    def test_a_foreign_command_is_never_replaced(self):
        mine = self.home / ".local/bin/mytool"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine")
        self.add()
        self.assertEqual(mine.read_text(), "mine")

    def test_preview_changes_nothing_then_update_applies(self):
        self.add()
        head = self.git("rev-parse", "HEAD", repo=self.clone)
        self.edit_tool('"greeting": "hello"', '"greeting": "hi"')
        self.publish("say hi")
        self.assertIn("say hi", self.yard("update", "--preview"))
        self.assertEqual(self.git("rev-parse", "HEAD", repo=self.clone), head)
        self.yard("update")
        self.assertNotEqual(self.git("rev-parse", "HEAD", repo=self.clone), head)

    def test_a_red_update_goes_back_and_restores_the_config(self):
        self.add()
        self.config.write_text('greeting = "mine"\n')
        head = self.git("rev-parse", "HEAD", repo=self.clone)
        self.edit_tool("def install(enable):\n    path = config_path()\n",
                       "def install(enable):\n    path = config_path()\n    open(path, 'w').write('broken = 1')\n")
        self.publish("a release that breaks the config")
        self.assertIn("ROLLBACK", self.yard("update", code=3))
        self.assertEqual(self.git("rev-parse", "HEAD", repo=self.clone), head)
        self.assertEqual(self.config.read_text(), 'greeting = "mine"\n')

    def test_a_unit_added_by_a_bad_release_is_removed_and_systemd_reloaded(self):
        self.add()
        self.edit_tool("UNITS: dict[str, tuple[str, tuple[str, ...]]] = {}",
                       'UNITS = {"mytool-new": ("hello", ("OnCalendar=daily",))}')
        self.edit_tool('    return out\n\n\ndef doctor(as_json):',
                       '    return out + [("failure", "broken", "bad release")]\n\n\ndef doctor(as_json):')
        self.publish("adds a unit and fails its own check")
        self.yard("update", code=3)
        self.assertEqual(list((self.home / ".config/systemd/user").glob("mytool*")), [])
        calls = self.calls.read_text().splitlines()
        self.assertIn("--user daemon-reload", calls[-2:])

    def test_modified_clone_is_left_alone(self):
        self.add()
        (self.clone / "mytool").write_text((self.clone / "mytool").read_text() + "# mine\n")
        self.edit_tool('"greeting": "hello"', '"greeting": "hi"')
        self.publish("say hi")
        self.yard("update", code=2)
        self.assertTrue((self.clone / "mytool").read_text().endswith("# mine\n"))

    def test_a_tag_is_fetched(self):
        self.add()
        self.edit_tool('"greeting": "hello"', '"greeting": "hi"')
        self.publish("say hi")
        self.git("tag", "v2")
        self.yard("update", "mytool", "--tag", "v2")
        self.assertIn('"hi"', (self.clone / "mytool").read_text())

    def test_tailnet_is_recorded_only_on_request(self):
        self.yard("identity", "--name", "Ada")
        self.assertEqual(self.yard("address").strip(), "127.0.0.1")
        self.yard("identity", "--tailnet-refresh")
        self.assertEqual(self.yard("address").strip(), "100.64.0.9")
        self.assertTrue(list((self.home / ".config/saddlery").glob("identity.toml.bak-*")))

    def test_approvals_of_several_tools_in_one_list(self):
        helper = (ROOT / "helpers" / "approvals.py").read_text()
        (self.upstream / "approvals.py").write_text(helper)
        self.edit_tool('    add_common_verbs(sub)\n', '''    add_common_verbs(sub)
    p = sub.add_parser("approvals")
    p.add_argument("action")
    p.add_argument("id", nargs="?")
    p.add_argument("decision", nargs="?")
    p.add_argument("--json", action="store_true")
''')
        self.edit_tool('    code = run_common_verb(a)\n', '''    if a.command == "approvals":
        sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
        import pathlib

        import approvals
        store = pathlib.Path(os.path.expanduser("~/pending.json"))
        approvals.add(store, "p1", "Publish the post")
        if a.action == "decide":
            return 0 if approvals.decide(store, a.id, a.decision) else 1
        print(json.dumps(approvals.items(store)))
        return 0
    code = run_common_verb(a)
''')
        manifest = self.upstream / "tool.toml"
        manifest.write_text(manifest.read_text().replace("approvals = false", "approvals = true"))
        self.publish("approvals")
        self.add()
        self.assertEqual(json.loads(self.yard("approvals", "--json"))[0]["id"], "p1")
        self.yard("approvals", "decide", "mytool", "p1", "approve")
        self.assertIn("Nothing waiting", self.yard("approvals"))
        self.yard("approvals", "decide", "mytool", "p1", "reject", code=1)


class Checker(Sandbox):
    def test_the_template_passes(self):
        done = self.run_cmd(CHECK, str(self.upstream))
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_overwriting_a_config_and_personal_paths_are_failures(self):
        self.edit_tool('with open(path, "x", encoding="utf-8") as f:', 'with open(path, "w", encoding="utf-8") as f:')
        done = self.run_cmd(CHECK, str(self.upstream))
        self.assertIn("overwrote a config", done.stdout)
        (self.upstream / "notes.md").write_text("see /home/" + "someone/x\n")
        self.publish("path")
        done = self.run_cmd(CHECK, str(self.upstream))
        self.assertEqual(done.returncode, 1)
        self.assertIn("personal /home path", done.stdout)


if __name__ == "__main__":
    unittest.main()
