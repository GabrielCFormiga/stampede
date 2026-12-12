"""Check the library or the exact Git index and proposed commit message."""

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUNCTUATION = re.compile(r"[\u2013\u2014\u003b\u00b7\u2022\u22c5\u2027]")
CREDIT = re.compile(
    r"\U0001f916|"
    r"\[(?:ai|ia|claude|codex|gemini|copilot|chatgpt)(?:[- ](?:assisted|generated))?\](?!\()|"
    r"\b(?:ai|ia)[- ](?:generated|assisted|assistida)\b|"
    r"(?:generated|written|created|assisted|powered|gerad[oa]|escrit[oa])\s+"
    r"(?:by|with|using|por|com)\s+[\[*_]*(?:anthropic|openai|claude|codex|gemini|"
    r"copilot|github copilot|chatgpt|cursor|gpt|ai|ia)\b|"
    r"^\s*(?:ai|ia|co[- ]authored[- ]by|generated-by|assisted-by|signed-off-by|reviewed-by)"
    r"\s*:.*\b(?:claude|codex|gemini|copilot|chatgpt|cursor|gpt|openai|anthropic|ai|ia|bot)\b",
    re.I,
)
HEADER = re.compile(
    r"---\nname: ([a-z0-9]+(?:-[a-z0-9]+)*)\n"
    r"description: '((?:[^'\n]|'')+)'\n---\n\s*# \S"
)
ROUTER = "skills/stampede/SKILL.md"
ROUTE = re.compile(r"^\|[^|]+\|\s*`([a-z0-9-]+)`\s*\|\s*$", re.M)


def violations(label, content):
    for index, line in enumerate(content.splitlines(), 1):
        if PUNCTUATION.search(line):
            yield f"{label}:{index} forbidden punctuation"
        if CREDIT.search(line):
            yield f"{label}:{index} attribution tag"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def files(staged):
    options = [] if staged else ["--others", "--cached", "--exclude-standard"]
    for raw in git("ls-files", "-z", *options).split(b"\0"):
        if not raw:
            continue
        name = raw.decode()
        path = ROOT / name
        if not staged and (path.is_symlink() or not path.is_file()):
            continue
        data = git("show", ":" + name) if staged else path.read_bytes()
        if b"\0" not in data:
            yield name, data.decode("utf-8-sig").replace("\r\n", "\n")


def validate(entries):
    readme = entries.get("README.md", "")
    skills = set()
    for name, content in entries.items():
        yield from violations(name, content)
        if not name.startswith("skills/") or not name.endswith("/SKILL.md"):
            continue
        skills.add(name.split("/")[1])
        match = HEADER.match(content)
        if (not match or name != f"skills/{match[1]}/SKILL.md"
                or len(match[1]) > 64 or not 1 <= len(match[2].strip()) <= 1024):
            yield f"{name} invalid skill header or path"
        if f"]({name})" not in readme:
            yield f"{name} missing from README"
    if not skills:
        yield "No skills found"
    if ROUTER in entries:
        routes = Counter(ROUTE.findall(entries[ROUTER]))
        for skill in sorted((skills - {"stampede"}) | set(routes)):
            if skill == "stampede" or skill not in skills:
                yield f"{ROUTER} invalid route to {skill}"
            elif routes[skill] != 1:
                yield f"{ROUTER} expected one route to {skill}"
    for link in re.findall(r"\]\((skills/[^)]+)\)", readme):
        if link not in entries:
            yield f"README links to missing {link}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit-msg", type=Path)
    args = parser.parse_args()
    problems = []
    if args.commit_msg:
        message = args.commit_msg.read_text(encoding="utf-8")
        problems.extend(violations("commit", message))
    problems.extend(validate(dict(files(bool(args.commit_msg)))))
    if problems:
        sys.exit("\n".join(problems))
    print("stampede checks passed")
