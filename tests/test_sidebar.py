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
    data["scans"] += 1
    row = data["row"].copy()
    if data.get("snapshots"):
        row.update(data["snapshots"].pop(0))
    result = dict(truncated=data.get("truncated", False), worktrees=[row])
else:
    assert args[args.index("--worktree") + 1] == tree["address"]["worktree"]
    if cmd == ["worktree", "show"]:
        data["reads"] += 1
        if data.get("rename_at") == data["reads"]:
            tree["displayName"] = "My notes"
        result = dict(worktree=tree)
    elif cmd == ["worktree", "set"]:
        assert len(args) == 9 and args[4] == "--display-name"
        data["scans_at_write"] = data["scans"]
        data["writes"].append(args[5])
        if not data.get("deny"):
            tree["displayName"] = args[5] or "review/timer"
            tree["displayNameMode"] = "fixed" if args[5] else "automatic"
            for port in data["ports"]:
                if port.get("owner"):
                    port["owner"]["displayName"] = tree["displayName"]
            if data.pop("new_head", False):
                tree["head"] = "c" * 40
            if data.pop("new_work", False):
                (Path(tree["path"]) / "draft.txt").write_text("keep me")
            if data.pop("new_listener", False):
                data["ports"].append(dict(kind="workspace"))
            if data.pop("lost_pane", False):
                data["terminals"] = []
                data["row"].update(liveTerminalCount=0, hasAttachedPty=False, terminalVerdict="none")
            if data.pop("replaced_pty", False):
                data["terminals"][0]["ptyId"] = "replacement"
            if data.pop("changed_port", False):
                data["ports"][0]["port"] += 1
        result = dict(worktree=tree)
    elif cmd == ["terminal", "list"]:
        result = dict(truncated=data.get("terminal_truncated", False), terminals=data["terminals"])
    else:
        assert args[0] == "ports"
        result = dict(executionHostId="local", ports=data["ports"])
        result.update(data.get("scan", {}))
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
        self.data = dict(tree=self.tree, row=self.row, reads=0, scans=0, writes=[], ports=[], terminals=[])
        self.env = dict(os.environ, XDG_STATE_HOME=str(self.root / "state"))
        for key in ("ORCA_WORKTREE_ID", "ORCA_TERMINAL_HANDLE", "ORCA_PANE_KEY"):
            self.env.pop(key, None)

    def invoke(self, action, *extra, success=True):
        self.path.write_text(json.dumps(self.data))
        result = subprocess.run(
            [sys.executable, str(self.script), action, "--cli", str(self.cli),
             "--worktree", SELECTOR, "--path", str(self.checkout), "--head", self.head, *extra],
            cwd=self.root, capture_output=True, text=True,
            env=self.env,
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

    def reporter(self):
        self.row.update(agents=[dict(orcaSessionId="reporter", paneKey="tab:a",
                                     agentType="codex", hasLivePty=True)],
                        liveTerminalCount=1, hasAttachedPty=True, terminalVerdict="live")
        self.data["terminals"] = [
            dict(handle="agent", tabId="tab", leafId="a", agentIdentity="codex",
                 connected=True, orphaned=False, ptyId="pty", executionHostId="local",
                 worktreeId=self.tree["id"])
        ]

    def test_reporter_with_verified_idle_shell(self):
        self.reporter()
        self.row["liveTerminalCount"] = 2
        self.data["terminals"].append(dict(handle="setup", tabId="tab", leafId="b", lastOutputAt=10))
        self.invoke("ready", success=False)
        self.invoke("after-exit", "--session", "other", success=False)
        self.invoke("after-exit", "--session", "reporter", success=False)
        self.invoke("after-exit", "--session", "reporter", "--idle-terminal", "setup")
        self.assertEqual(self.data["writes"], [EXIT])
        self.row.update(agents=[], liveTerminalCount=0, hasAttachedPty=False, terminalVerdict="none")
        self.data["terminals"] = []
        self.invoke("ready")
        self.assertEqual(self.data["writes"], [EXIT, READY])

    def test_reporter_must_match_one_live_agent_terminal(self):
        self.reporter()
        self.data["terminals"] = []
        self.row.update(liveTerminalCount=0, hasAttachedPty=False, terminalVerdict="none")
        self.invoke("after-exit", "--session", "reporter", success=False)
        self.reporter()
        self.data["terminals"].append(dict(self.data["terminals"][0], handle="second"))
        self.row["liveTerminalCount"] = 2
        self.invoke("after-exit", "--session", "reporter", success=False)
        for agent, terminal in [({"hasLivePty": False}, {}), ({"paneKey": None}, {}),
                                ({}, {"orphaned": True}), ({}, {"connected": False}),
                                ({}, {"agentIdentity": "claude"}), ({}, {"agentIdentity": None}),
                                ({}, {"worktreeId": "other"})]:
            with self.subTest(agent=agent, terminal=terminal):
                self.reporter()
                self.row["agents"][0].update(agent)
                self.data["terminals"][0].update(terminal)
                self.invoke("after-exit", "--session", "reporter", success=False)
        self.assertEqual(self.data["writes"], [])

    def test_reporter_disappears_or_is_replaced_during_write(self):
        for change in ("lost_pane", "replaced_pty"):
            with self.subTest(change=change):
                self.reporter()
                self.data[change] = True
                self.data["writes"] = []
                self.invoke("after-exit", "--session", "reporter", success=False)
                self.assertEqual(self.data["writes"], [EXIT, NAME])

    def test_after_exit_with_unproven_codex_listener(self):
        self.reporter()
        self.data["ports"] = [dict(kind="workspace", processName="codex",
                                   owner=dict(confidence="cwd"))]
        result = self.invoke("after-exit", "--session", "reporter", success=False)
        self.assertIn("from outside", result)
        self.assertIn("ready", result)
        self.assertEqual(self.data["writes"], [])
        self.data["ports"] = []
        self.invoke("after-exit", "--session", "reporter")
        self.assertEqual(self.data["writes"], [EXIT])

    def test_unavailable_scan_and_active_listener_are_distinct(self):
        for action in ("ready", "after-exit"):
            args = [action]
            if action == "after-exit":
                self.reporter()
                args.extend(["--session", "reporter"])
            self.data.update(scan=dict(unavailableReason="busy"), ports=[])
            result = self.invoke(*args, success=False)
            self.assertIn("Port scan unavailable", result)
            self.assertIn("busy", result)
            for scan in (dict(executionHostId="remote"), dict(truncated=True)):
                self.data["scan"] = scan
                self.assertIn("Port scan unavailable", self.invoke(*args, success=False))
            self.data.update(scan={}, ports=[dict(kind="workspace", port=8000)])
            self.assertIn("Active listener", self.invoke(*args, success=False))
            self.assertEqual(self.data["writes"], [])

    def codex_listener(self, *, direct=False, group=None, foreground=None):
        self.reporter()
        # The test process launches the helper. Model it as Codex or its command shell.
        pid = os.getpid() if direct else 4200
        self.env.update(ORCA_TERMINAL_HANDLE="agent", ORCA_PANE_KEY="tab:a",
                        ORCA_WORKTREE_ID=self.tree["id"], PATH=str(self.root) + os.pathsep + os.environ["PATH"])
        self.data["ports"] = [dict(kind="workspace", processName="codex", pid=pid, port=8000,
                                   owner=dict(confidence="cwd", worktreeId=self.tree["id"],
                                              path=str(self.checkout)))]
        ps = self.root / "ps"
        ps.write_text(f"""#!/usr/bin/env python3
import sys
target = sys.argv[sys.argv.index("-p") + 1]
print("100 {group or pid} {foreground or pid} codex" if target == "{pid}" else "{pid} 101 0 /bin/zsh")
""")
        ps.chmod(0o700)

    def test_listener_requires_foreground_group(self):
        self.codex_listener(group=4200, foreground=4201)
        self.invoke("after-exit", "--session", "reporter", success=False)
        self.assertEqual(self.data["writes"], [])

    def test_listener_requires_foreground_group_leader(self):
        self.codex_listener(group=4100, foreground=4100)
        self.invoke("after-exit", "--session", "reporter", success=False)
        self.assertEqual(self.data["writes"], [])

    def test_listener_owned_by_direct_codex_parent(self):
        self.codex_listener(direct=True)
        self.invoke("after-exit", "--session", "reporter")
        self.assertEqual(self.data["writes"], [EXIT])

    def test_block_unverified_listeners(self):
        for case in ("other pid", "wrong terminal", "other workspace", "unknown owner",
                     "extra listener", "unavailable", "wrong caller workspace", "missing pane"):
            with self.subTest(case=case):
                self.codex_listener()
                port = self.data["ports"][0]
                if case == "other pid":
                    port["pid"] = 4201
                elif case == "wrong terminal":
                    self.env["ORCA_TERMINAL_HANDLE"] = "other"
                elif case == "wrong caller workspace":
                    self.env["ORCA_WORKTREE_ID"] = "other"
                elif case == "missing pane":
                    del self.env["ORCA_PANE_KEY"]
                elif case == "other workspace":
                    port["owner"]["worktreeId"] = "other"
                elif case == "unknown owner":
                    del port["owner"]
                elif case == "extra listener":
                    self.data["ports"].append(dict(port, port=8001))
                elif case == "unavailable":
                    (self.root / "ps").write_text("#!/bin/sh\nexit 1\n")
                self.invoke("after-exit", "--session", "reporter", success=False)
                self.assertEqual(self.data["writes"], [])

    def test_only_foreground_reporting_process_can_own_listener(self):
        self.codex_listener()
        self.invoke("after-exit", "--session", "reporter")
        self.assertEqual(self.data["writes"], [EXIT])
        self.row.update(agents=[], liveTerminalCount=0, hasAttachedPty=False, terminalVerdict="none")
        self.data["terminals"] = []
        self.invoke("ready", success=False)
        self.assertEqual(self.data["writes"], [EXIT])

    def test_verified_listener_does_not_exempt_other_agents_or_pending_work(self):
        self.codex_listener()
        self.row["agents"].append(dict(orcaSessionId="second", paneKey="tab:b"))
        self.invoke("after-exit", "--session", "reporter", success=False)
        self.row["agents"].pop()
        (self.checkout / "draft.txt").write_text("keep")
        self.assertIn("untracked files", self.invoke("after-exit", "--session", "reporter", success=False))
        self.assertEqual(self.data["writes"], [])

    def test_changed_listener_revokes_conditional_mark(self):
        self.codex_listener()
        self.data["changed_port"] = True
        self.invoke("after-exit", "--session", "reporter", success=False)
        self.assertEqual(self.data["writes"], [EXIT, NAME])

    def test_ready_reports_terminal_fields_and_bounds_rechecks(self):
        self.row.update(hasAttachedPty=True, terminalVerdict="live", liveTerminalCount=1)
        result = self.invoke("ready", success=False)
        for field in ("liveTerminalCount=1", "terminalVerdict='live'", "hasAttachedPty=True",
                      "expected 0", "expected 'none'", "expected False"):
            self.assertIn(field, result)
        self.assertEqual(self.data["scans"], 3)
        self.assertEqual(self.data["writes"], [])
        self.row.update(hasAttachedPty=False, terminalVerdict="none", liveTerminalCount=0)
        self.invoke("ready")
        self.assertEqual(self.data["writes"], [READY])

    def test_ready_needs_two_fresh_consistent_reads_after_mismatch(self):
        self.data["snapshots"] = [{}, dict(hasAttachedPty=True)]
        self.invoke("ready")
        self.assertEqual(self.data["scans_at_write"], 4)
        self.assertEqual(self.data["writes"], [READY])

    def test_ready_stops_if_agent_appears_during_recheck(self):
        self.data["snapshots"] = [dict(hasAttachedPty=True), dict(agents=[dict(orcaSessionId="new")])]
        self.assertIn("Another session", self.invoke("ready", success=False))
        self.assertEqual(self.data["scans"], 2)
        self.assertEqual(self.data["writes"], [])

    def test_no_retry_for_incomplete_list_or_after_write(self):
        self.data["terminal_truncated"] = True
        self.assertIn("truncated=True", self.invoke("ready", success=False))
        self.assertEqual(self.data["scans"], 1)
        self.assertEqual(self.data["writes"], [])
        self.data.update(terminal_truncated=False, snapshots=[{}, {}, dict(hasAttachedPty=True)])
        self.assertIn("hasAttachedPty=True", self.invoke("ready", success=False))
        self.assertEqual(self.data["writes"], [READY, NAME])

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
