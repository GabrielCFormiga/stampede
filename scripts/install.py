"""Expose selected skills in a project without replacing existing skills."""

import argparse
import shutil
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "skills"


def installation_state(src, dest):
    if dest.is_symlink():
        return "linked" if dest.resolve() == src else "different"
    if not dest.exists():
        return "missing"
    if dest.is_dir() and same_files(src, dest):
        return "matching copy"
    return "different"


def install(target, names, copy=False, preview=False, diagnose=False):
    root = target.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"Expected a project directory at {root}")
    available = {p.name: p for p in SOURCE.iterdir() if (p / "SKILL.md").is_file()}
    selected = sorted(set(names or available))
    unknown = set(selected) - available.keys()
    if unknown:
        raise ValueError("Unknown skills: " + ", ".join(sorted(unknown)))

    if diagnose:
        print(f"Source: {SOURCE}")
    pending = []
    for folder in (".agents", ".claude"):
        destination = root / folder / "skills"
        if destination.resolve() != destination:
            raise ValueError(f"Refusing redirected directory {destination}")
        for name in selected:
            src = available[name]
            dest = destination / name
            state = installation_state(src, dest)
            if diagnose:
                print(f"{state:14} {dest}")
                continue
            if state == "different" or (copy and state == "linked"):
                raise ValueError(f"Existing skill differs at {dest}")
            if state == "missing":
                pending.append((src, dest))

    if diagnose:
        return
    for src, dest in pending:
        print("Copy" if copy else "Link", dest)
        if preview:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if copy:
            shutil.copytree(src, dest)
        else:
            dest.symlink_to(src, target_is_directory=True)
    print(f"{len(pending)} destinations {'planned' if preview else 'created'}")


def same_files(src, dest):
    def contents(folder):
        files = {}
        for path in folder.rglob("*"):
            if path.is_symlink():
                return None
            if path.is_file():
                files[path.relative_to(folder)] = path.read_bytes()
        return files

    expected = contents(src)
    return expected is not None and expected == contents(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("skills", nargs="*")
    parser.add_argument("--copy", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--diagnose", action="store_true",
                      help="Compare both discovery directories without writing")
    args = parser.parse_intermixed_args()
    try:
        install(args.project, args.skills, args.copy, args.dry_run, args.diagnose)
    except (ValueError, OSError) as error:
        parser.error(str(error))
