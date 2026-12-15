"""Apply a verified close-worktree verdict to one local Orca display name."""

import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

PREFIX = {"ready": "🗑️ Ready to remove ", "after-exit": "🗑️ Only after exit "}
CHECK_ERRORS = (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def orca(args, *command):
    result = subprocess.run([args.cli, *command, "--environment", "local", "--json"],
                            capture_output=True, encoding="utf-8", timeout=30, check=True)
    reply = json.loads(result.stdout)
    require(reply["ok"] is True and isinstance(reply["result"], dict), "Orca did not confirm the request")
    return reply["result"]


def show(args, *, check_head=True):
    tree = orca(args, "worktree", "show", "--worktree", args.worktree)["worktree"]
    require(tree["address"]["environment"] == tree["hostId"] == "local"
            and tree["address"]["worktree"] == args.worktree
            and tree["path"] == args.path and (not check_head or tree["head"] == args.head)
            and tree["instanceId"] and tree["id"] and tree["isMainWorktree"] is False
            and tree["isBare"] is False and tree["isArchived"] is False,
            "Expected the verified local secondary checkout and revision")
    require(tree["displayNameMode"] in ("fixed", "automatic") and tree["displayName"],
            "Cannot restore this naming mode")
    return tree


def checkout(args):
    git = ["git", "--no-optional-locks", "-C", args.path]
    head = subprocess.check_output([*git, "rev-parse", "HEAD"], timeout=15)
    require(head.strip().decode() == args.head, "Git revision changed")
    status = subprocess.check_output([*git, "status", "--porcelain=v1", "-z",
                                      "--untracked-files=normal", "--ignored=matching"], timeout=30)
    require(all(item.startswith(b"!! ") for item in status.split(b"\0") if item),
            "Pending Git changes or untracked files")
    require(not status or args.reviewed_ignored, "Inspect ignored files before marking")
    return status


def foreground_codex(pid):
    # Accept only the process running this check, directly or via its command shell.
    # A child server or another Codex in the same directory can outlive the session.
    if os.name != "posix" or type(pid) is not int or pid <= 1:
        return False
    current = os.getppid()
    try:
        for _ in range(2):
            row = subprocess.check_output(
                ["ps", "-p", str(current), "-o", "ppid=,pgid=,tpgid=,comm="],
                text=True, stderr=subprocess.DEVNULL, timeout=3)
            parent, group, foreground, command = row.strip().split(None, 3)
            name = Path(command).name
            if current == pid:
                return name == "codex" and int(group) == int(foreground) == pid
            if name not in ("sh", "bash", "dash", "zsh", "fish"):
                return False
            current = int(parent)
    except CHECK_ERRORS:
        return False
    return False


def owns_listener(port, tree, agent, reporter):
    if not isinstance(port, dict) or not isinstance(port.get("owner"), dict):
        return False
    owner = port["owner"]
    if not (port.get("kind") == "workspace" and port.get("processName") == "codex"
            and type(port.get("port")) is int and 0 < port["port"] <= 65535
            and owner.get("confidence") in ("cwd", "command")
            and owner.get("worktreeId") == tree["id"] and owner.get("path") == tree["path"]):
        return False
    return (agent.get("agentType") == reporter["agentIdentity"] == "codex"
            and agent.get("hasLivePty") is True and reporter.get("connected") is True
            and reporter.get("orphaned") is False and reporter.get("ptyId")
            and reporter.get("executionHostId") == "local"
            and reporter.get("worktreeId") == os.environ.get("ORCA_WORKTREE_ID") == tree["id"]
            and os.environ.get("ORCA_TERMINAL_HANDLE") == reporter["handle"]
            and os.environ.get("ORCA_PANE_KEY") == agent["paneKey"]
            and foreground_codex(port.get("pid")))


def check_ports(args, tree, agent, reporter):
    try:
        scan = orca(args, "ports", "--worktree", args.worktree)
    except CHECK_ERRORS as error:
        raise ValueError("Port scan unavailable. Recheck from outside the checkout") from error
    reason = scan.get("unavailableReason")
    ports = scan.get("ports")
    require(scan.get("executionHostId") == "local" and not reason and not scan.get("truncated")
            and isinstance(ports, list),
            f"Port scan unavailable ({reason or 'incomplete local scan'}). Recheck from outside the checkout")
    if not ports:
        return
    require(args.action == "after-exit", "Active listener blocks ready. Recheck from outside after it exits")
    require(len(ports) == 1 and owns_listener(ports[0], tree, agent, reporter),
            "Active listener cannot be tied to the reporting process. "
            "Exit the session and recheck with ready from outside the checkout")
    # Orca updates owner.displayName when we change the sidebar title.
    return tuple(ports[0].get(key) for key in ("id", "pid", "port", "bindHost", "protocol"))


class TerminalMismatch(ValueError):
    """An empty terminal list may precede the workspace summary after exit."""


def check_terminals(row, terminals):
    live = terminals["terminals"]
    require(isinstance(live, list), "Invalid terminal list")
    require(terminals.get("truncated") is False, "Inconsistent terminal activity. "
            f"terminal list truncated={terminals.get('truncated')!r}, expected False")
    expected = dict(liveTerminalCount=len(live), terminalVerdict="live" if live else "none",
                    hasAttachedPty=bool(live))
    differences = [f"{key}={row.get(key)!r}, expected {value!r}" for key, value in expected.items()
                   if type(row.get(key)) is not type(value) or row[key] != value]
    if differences:
        message = "Inconsistent terminal activity. " + ". ".join(differences)
        if not live:
            raise TerminalMismatch(message)
        raise ValueError(message)
    return live


def activity(args, tree):
    listing = orca(args, "worktree", "ps", "--limit", "10000")
    require(listing["truncated"] is False, "Incomplete workspace list")
    rows = [row for row in listing["worktrees"] if row["path"] == args.path
            and row["hostId"] == "local"]
    require(len(rows) == 1, "Missing or ambiguous local checkout")
    row = rows[0]
    require(row["workspaceKind"] == "git" and row["address"]["worktree"] == args.worktree
            and row["address"]["environment"] == "local"
            and row["worktreeId"] == tree["id"] and row["worktreeInstanceId"] == tree["instanceId"]
            and row["branch"] == tree["branch"] and row["isMainWorktree"] is False
            and row["childWorktreeIds"] == tree["childWorktreeIds"] == [],
            "Unverified workspace or child activity")
    require(row.get("unverifiableTerminalCount") == 0,
            f"unverifiableTerminalCount={row.get('unverifiableTerminalCount')!r}, expected 0")
    agents = row["agents"]
    agent = None
    if args.action == "after-exit":
        require(args.session and len(agents) == 1 and isinstance(agents[0], dict)
                and agents[0].get("orcaSessionId") == args.session
                and not agents[0].get("children"), "Expected only the reporting session")
        agent = agents[0]
        require(agent.get("paneKey") and agent.get("hasLivePty", True) is True,
                "Missing live reporting pane")
    else:
        require(agents == [] and not args.session, "Another session is attached")

    live = check_terminals(row, orca(args, "terminal", "list", "--worktree", args.worktree))
    reporter = None
    idle = {}
    for terminal in live:
        require(isinstance(terminal, dict) and terminal.get("handle") and not terminal.get("orphaned")
                and terminal.get("connected", True) is True, "Orphaned or disconnected terminal")
        require(terminal.get("worktreeId", tree["id"]) == tree["id"]
                and terminal.get("executionHostId", "local") == "local",
                "Terminal belongs to another workspace or host")
        if agent and agent["paneKey"] == f"{terminal['tabId']}:{terminal['leafId']}":
            require(reporter is None and terminal.get("agentIdentity")
                    and terminal["agentIdentity"] == agent.get("agentType", terminal["agentIdentity"]),
                    "Ambiguous or mismatched reporting terminal")
            reporter = terminal
            continue
        require(not terminal.get("agentIdentity"), "Another agent is attached")
        idle[terminal["handle"]] = terminal["lastOutputAt"]
    require(not agent or reporter, "Missing reporting terminal")
    require(len(idle) + bool(reporter) == len(live) and (not reporter or reporter["handle"] not in idle),
            "Duplicate terminal handle")
    require(set(idle) == set(args.idle_terminal), "Check each additional shell for active work")
    listener = check_ports(args, tree, agent, reporter)
    identity = reporter and (agent["paneKey"], reporter["handle"], reporter["agentIdentity"],
                             reporter.get("ptyId"), reporter.get("incarnationId"))
    return identity, idle, listener, checkout(args)


def stable_activity(args, tree):
    # Restart both reads after a transient mismatch. Never retry a write or its final check.
    for attempt in range(3):
        try:
            observed = activity(args, tree)
            require(activity(args, tree) == observed, "Checkout or terminal activity changed")
            return observed
        except TerminalMismatch:
            if args.action != "ready" or attempt == 2:
                raise
            time.sleep(0.25)


def title(tree):
    return [tree["displayNameMode"], tree["displayName"]]


def save(state, head, original, before, applied):
    pending = state.with_suffix(".tmp")
    with pending.open("x", encoding="utf-8") as out:
        json.dump(dict(original=original, head=head, before=before, applied=applied), out)
    pending.replace(state)


def set_title(args, tree, desired, *, check_head=True):
    name = "" if desired[0] == "automatic" else desired[1]
    try:
        orca(args, "worktree", "set", "--worktree", args.worktree, "--display-name", name)
    except CHECK_ERRORS:
        # The host may have applied the write even if the reply was lost.
        pass
    latest = show(args, check_head=check_head)
    require(latest["instanceId"] == tree["instanceId"] and latest["id"] == tree["id"]
            and latest["displayNameMode"] == desired[0]
            and (desired[0] == "automatic" or title(latest) == desired),
            "Orca did not confirm the requested title. Inspect before retrying")
    return latest


def revoke(args, tree, state, expected, original):
    # A changed revision invalidates readiness but does not transfer title ownership.
    latest = show(args, check_head=False)
    require(latest["instanceId"] == tree["instanceId"] and latest["id"] == tree["id"]
            and title(latest) == expected, "Workspace or title changed. Inspect the mark manually")
    set_title(args, tree, original, check_head=False)
    state.unlink()


def apply(args, tree, state):
    current = title(tree)
    if state.exists():
        record = json.loads(state.read_text(encoding="utf-8"))
        require(current in (record["before"], record["applied"]),
                "The title changed outside Stampede. Leave it untouched")
        original = record["original"]
    else:
        require(not current[1].startswith(tuple(PREFIX.values())), "Unowned mark. Leave it untouched")
        if args.action == "clear":
            return "No saved mark"
        original = current

    clearing = args.action == "clear"
    if clearing:
        desired = original
    else:
        observed = stable_activity(args, tree)
        desired = ["fixed", PREFIX[args.action] + original[1]]
    latest = show(args)
    require(latest["instanceId"] == tree["instanceId"] and latest["id"] == tree["id"]
            and latest["branch"] == tree["branch"] and latest["childWorktreeIds"] == tree["childWorktreeIds"]
            and title(latest) == current, "Workspace changed before marking")

    # Journal both possible titles before set. A lost reply must never cause a blind retry.
    if current != desired:
        if not clearing:
            save(state, args.head, original, current, desired)
        latest = set_title(args, tree, desired, check_head=clearing)
    if clearing:
        state.unlink()
    else:
        try:
            require(latest["head"] == args.head and latest["branch"] == tree["branch"]
                    and activity(args, latest) == observed, "Activity changed during marking")
        except CHECK_ERRORS as error:
            revoke(args, tree, state, desired, original)
            raise ValueError(f"Restored the original title after a failed check: {error}") from error
        save(state, args.head, original, desired, desired)
    return latest["displayName"]


def mark(args):
    require(args.worktree.startswith("identity:") and args.head and Path(args.path).is_absolute(),
            "Use the exact identity selector, absolute path and full revision")
    if args.action == "ready":
        require(not Path.cwd().is_relative_to(Path(args.path).resolve()),
                "Verify readiness from outside the target checkout")
    tree = show(args)
    key = json.dumps(["local", args.worktree, tree["instanceId"], tree["id"], args.path])
    root = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    require(root.is_absolute(), "Expected an absolute state directory")
    directory = root / "stampede" / "marks"
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    state = directory / (hashlib.sha256(key.encode()).hexdigest() + ".json")
    lock = state.with_suffix(".lock")
    lock.mkdir()
    try:
        return apply(args, tree, state)
    finally:
        lock.rmdir()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=[*PREFIX, "clear"])
    parser.add_argument("--cli", required=True, help="Executable resolved by the Orca guide")
    parser.add_argument("--worktree", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--session", help="Reporting orcaSessionId for after-exit")
    parser.add_argument("--reviewed-ignored", action="store_true",
                        help="Ignored files were checked and contain no unique work")
    parser.add_argument("--idle-terminal", action="append", default=[], help="Verified idle shell handle")
    try:
        print(mark(parser.parse_args()))
    except CHECK_ERRORS as error:
        parser.error(str(error))
