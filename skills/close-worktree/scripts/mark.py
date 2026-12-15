"""Apply a verified close-worktree verdict to one local Orca display name."""

import argparse
import hashlib
import json
import os
import subprocess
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
    require(reply["ok"] is True, "Orca did not confirm the request")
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


def activity(args, tree):
    listing = orca(args, "worktree", "ps", "--limit", "10000")
    require(listing["truncated"] is False, "Incomplete workspace list")
    rows = [row for row in listing["worktrees"] if row["path"] == args.path
            and row["hostId"] == "local"]
    require(len(rows) == 1, "Missing or ambiguous local checkout")
    row = rows[0]
    require(row["workspaceKind"] == "git" and row["address"]["worktree"] == args.worktree
            and row["worktreeId"] == tree["id"] and row["worktreeInstanceId"] == tree["instanceId"]
            and row["branch"] == tree["branch"] and row["isMainWorktree"] is False
            and row["childWorktreeIds"] == tree["childWorktreeIds"] == []
            and row["unverifiableTerminalCount"] == 0, "Unverified workspace or child activity")
    agents = row["agents"]
    reporter = None
    if args.action == "after-exit":
        require(args.session and len(agents) == 1 and agents[0]["orcaSessionId"] == args.session
                and not agents[0].get("children"), "Expected only the reporting session")
        reporter = agents[0].get("paneKey")
    else:
        require(agents == [] and not args.session, "Another session is attached")

    target = ["--worktree", args.worktree]
    ports = orca(args, "ports", *target)
    require(ports["executionHostId"] == "local" and not ports.get("unavailableReason")
            and ports["ports"] == [], "Active ports or unavailable port scan")
    terminals = orca(args, "terminal", "list", *target)
    live = terminals["terminals"]
    require(terminals["truncated"] is False and len(live) == row["liveTerminalCount"]
            and row["terminalVerdict"] == ("live" if live else "none")
            and row["hasAttachedPty"] is bool(live), "Inconsistent terminal activity")
    idle = {}
    for terminal in live:
        if reporter and reporter == f"{terminal['tabId']}:{terminal['leafId']}":
            continue
        require(not terminal.get("agentIdentity") and not terminal.get("orphaned"),
                "Another agent or orphaned terminal is attached")
        idle[terminal["handle"]] = terminal["lastOutputAt"]
    require(set(idle) == set(args.idle_terminal), "Check each additional shell for active work")
    return reporter, idle, checkout(args)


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
        observed = activity(args, tree)
        desired = ["fixed", PREFIX[args.action] + original[1]]
        require(activity(args, tree) == observed, "Checkout or terminal activity changed")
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
