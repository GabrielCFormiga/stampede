import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts.install import SOURCE, install

SELECTOR = "identity:wt2:local:example"
NAME = "[PR 87] Timer reload"
READY = "🗑️ Ready to remove " + NAME
EXIT = "🗑️ Only after exit " + NAME

# Simulate the installed CLI across separate invocations and lost responses.
CLI = '''#!/usr/bin/env python3
import json
import sys
from pathlib import Path

path = Path("orca.json")
data = json.loads(path.read_text())
tree = data["tree"]
args = sys.argv[1:]
assert args[-3:] == ["--environment", "local", "--json"]
cmd = args[:2]
if cmd == ["worktree", "ps"]:
    result = dict(truncated=data.get("truncated", False), worktrees=[data["row"]])
else:
    assert args[args.index("--worktree") + 1] == tree["address"]["worktree"]
    if cmd == ["worktree", "show"]:
        data["reads"] += 1
        if data.get("rename_at") == data["reads"]:
            tree["displayName"] = "My notes"
        result = dict(worktree=tree)
    elif cmd == ["worktree", "set"]:
        assert len(args) == 9 and args[4] == "--display-name"
        data["writes"].append(args[5])
        if not data.get("deny"):
            tree["displayName"] = args[5] or "review/timer"
            tree["displayNameMode"] = "fixed" if args[5] else "automatic"
            if data.pop("new_head", False):
                tree["head"] = "c" * 40
            if data.pop("new_work", False):
                (Path(tree["path"]) / "draft.txt").write_text("keep me")
            if data.pop("new_listener", False):
                data["ports"].append(dict(kind="workspace"))
        result = dict(worktree=tree)
    elif cmd == ["terminal", "list"]:
        result = dict(truncated=False, terminals=data["terminals"])
    else:
        assert args[0] == "ports"
        result = dict(executionHostId="local", ports=data["ports"])
path.write_text(json.dumps(data))
if cmd == ["worktree", "set"] and (data.get("lost") or data.get("deny")):
    sys.exit(1)
print(json.dumps(dict(ok=True, result=result)))
'''


@unittest.skipIf(os.name == "nt", "Fake CLI uses a POSIX executable")
class SidebarTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.cli = self.root / "fixture cli"
        self.cli.write_text(CLI)
        self.cli.chmod(0o700)
        self.path = self.root / "orca.json"
        self.script = SOURCE / "close-worktree/scripts/mark.py"
        self.checkout = self.root / "checkout"
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(SOURCE.parent), str(self.checkout)],
                       check=True)
        self.head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.checkout,
                                            text=True).strip()
        common = dict(address=dict(environment="local", worktree=SELECTOR),
                      path=str(self.checkout), hostId="local", isMainWorktree=False,
                      isArchived=False, childWorktreeIds=[], branch="refs/heads/review/timer")
        self.tree = dict(common, id="repo::tree", instanceId="one", isBare=False,
                         displayName=NAME, displayNameMode="fixed", head=self.head)
        self.row = dict(common, worktreeId="repo::tree", worktreeInstanceId="one",
                        workspaceKind="git", agents=[], liveTerminalCount=0,
                        unverifiableTerminalCount=0, terminalVerdict="none", hasAttachedPty=False)
        self.data = dict(tree=self.tree, row=self.row, reads=0, writes=[], ports=[], terminals=[])

    def invoke(self, action, *extra, success=True):
        self.path.write_text(json.dumps(self.data))
        result = subprocess.run(
            [sys.executable, str(self.script), action, "--cli", str(self.cli),
             "--worktree", SELECTOR, "--path", str(self.checkout), "--head", self.head, *extra],
            cwd=self.root, capture_output=True, text=True,
            env=dict(os.environ, XDG_STATE_HOME=str(self.root / "state")),
        )
        self.data = json.loads(self.path.read_text())
        self.tree, self.row = self.data["tree"], self.data["row"]
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout + result.stderr

    def test_copy_survives_reload_lost_receipt_and_undo(self):
        with redirect_stdout(io.StringIO()):
            install(self.root, ["close-worktree"], copy=True)
        self.script = self.root / ".agents/skills/close-worktree/scripts/mark.py"
        self.data["lost"] = True
        self.invoke("ready")
        self.invoke("ready")
        self.assertEqual(self.tree["displayName"], READY)
        self.invoke("clear")
        self.assertEqual(self.data["writes"], [READY, NAME])

    def test_restore_automatic_name(self):
        self.tree.update(displayName="review/timer", displayNameMode="automatic")
        self.invoke("ready")
        self.invoke("clear")
        self.assertEqual(self.data["writes"][-1], "")
        self.assertEqual(self.tree["displayNameMode"], "automatic")

    def test_reporter_with_verified_idle_shell(self):
        self.row.update(agents=[dict(orcaSessionId="reporter", paneKey="tab:a")],
                        liveTerminalCount=2, hasAttachedPty=True, terminalVerdict="live")
        self.data["terminals"] = [
            dict(handle="agent", tabId="tab", leafId="a", agentIdentity="codex"),
            dict(handle="setup", tabId="tab", leafId="b", lastOutputAt=10),
        ]
        self.invoke("ready", success=False)
        self.invoke("after-exit", "--session", "other", success=False)
        self.invoke("after-exit", "--session", "reporter", success=False)
        self.invoke("after-exit", "--session", "reporter", "--idle-terminal", "setup")
        self.assertEqual(self.data["writes"], [EXIT])
        self.row.update(agents=[], liveTerminalCount=0, hasAttachedPty=False, terminalVerdict="none")
        self.data["terminals"] = []
        self.invoke("ready")
        self.assertEqual(self.data["writes"], [EXIT, READY])

    def test_fail_closed(self):
        for key, value in [("isMainWorktree", True), ("head", "b" * 40),
                           ("hostId", "remote"), ("displayName", READY),
                           ("displayNameMode", "unknown")]:
            with self.subTest(key=key):
                old = self.tree[key]
                self.tree[key] = value
                self.invoke("ready", success=False)
                self.tree[key] = old
        for key, value in [("unverifiableTerminalCount", 1), ("workspaceKind", "folder"),
                           ("childWorktreeIds", ["busy"]), ("worktreeInstanceId", "other")]:
            with self.subTest(key=key):
                old = self.row[key]
                self.row[key] = value
                self.invoke("ready", success=False)
                self.row[key] = old
        self.data["truncated"] = True
        self.invoke("ready", success=False)
        self.data.update(truncated=False, ports=[dict(kind="workspace")])
        self.invoke("ready", success=False)
        self.assertEqual(self.data["writes"], [])

    def test_intervening_rename(self):
        self.data["rename_at"] = 2
        self.invoke("ready", success=False)
        self.assertEqual(self.data["writes"], [])

    def test_new_work_during_set_revokes_mark_even_after_lost_reply(self):
        self.data.update(new_work=True, lost=True)
        self.invoke("ready", success=False)
        self.assertEqual(self.data["writes"], [READY, NAME])
        self.assertEqual(self.tree["displayName"], NAME)
        self.assertEqual((self.checkout / "draft.txt").read_text(), "keep me")

    def test_revision_change_during_set_revokes_mark(self):
        self.data["new_head"] = True
        self.invoke("ready", success=False)
        self.assertEqual(self.data["writes"], [READY, NAME])

    def test_listener_during_set_restores_automatic_naming(self):
        self.tree.update(displayName="review/timer", displayNameMode="automatic")
        self.data["new_listener"] = True
        self.invoke("ready", success=False)
        self.assertEqual(self.tree["displayNameMode"], "automatic")

    def test_new_work_does_not_overwrite_intervening_manual_title(self):
        self.data.update(new_work=True, rename_at=4)
        self.invoke("ready", success=False)
        self.assertEqual(self.tree["displayName"], "My notes")
        self.assertEqual(self.data["writes"], [READY])

    def test_reused_path_does_not_inherit_ownership(self):
        self.invoke("ready")
        self.tree["instanceId"] = "replacement"
        self.row["worktreeInstanceId"] = "replacement"
        self.invoke("clear", success=False)
        self.assertEqual(self.data["writes"], [READY])

    def test_untracked_and_ignored_files(self):
        export = self.checkout / "export.csv"
        export.write_text("unique")
        self.invoke("ready", "--reviewed-ignored", success=False)
        with (self.checkout / ".git/info/exclude").open("a") as exclude:
            exclude.write("\nexport.csv\n")
        self.invoke("ready", success=False)
        self.assertEqual(self.data["writes"], [])
        (self.root / "backup.csv").write_bytes(export.read_bytes())
        self.assertEqual((self.root / "backup.csv").read_bytes(), export.read_bytes())
        self.invoke("ready", "--reviewed-ignored")
        self.assertEqual(self.data["writes"], [READY])
        (self.checkout / "README.md").write_text("new work")
        self.invoke("clear")
        self.invoke("ready", "--reviewed-ignored", success=False)
        self.assertEqual(self.data["writes"], [READY, NAME])

    def test_failed_write_and_manual_change(self):
        self.data["deny"] = True
        self.invoke("ready", success=False)
        self.data["deny"] = False
        self.invoke("ready")
        self.tree["displayName"] = "Personal title"
        self.invoke("clear", success=False)
        self.assertEqual(self.tree["displayName"], "Personal title")
