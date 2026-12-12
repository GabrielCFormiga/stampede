"""Expose selected skills in a project without replacing existing skills."""

import argparse
import shutil
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "skills"


def install(target, names, copy=False, preview=False):
    root = target.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"Expected a project directory at {root}")
    available = {p.name: p for p in SOURCE.iterdir() if (p / "SKILL.md").is_file()}
    selected = sorted(set(names or available))
    unknown = set(selected) - available.keys()
    if unknown:
        raise ValueError("Unknown skills: " + ", ".join(sorted(unknown)))

    pending = []
    for folder in (".agents", ".claude"):
        destination = root / folder / "skills"
        if destination.resolve() != destination:
            raise ValueError(f"Refusing redirected directory {destination}")
        for name in selected:
            src = available[name]
            dest = destination / name
            if not copy and dest.is_symlink() and dest.resolve() == src:
                continue
            if dest.is_dir() and not dest.is_symlink() and same_files(src, dest):
                continue
            if dest.exists() or dest.is_symlink():
                raise ValueError(f"Existing skill differs at {dest}")
            pending.append((src, dest))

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
        return {p.relative_to(folder): p.read_bytes()
                for p in folder.rglob("*") if p.is_file() and not p.is_symlink()}

    return contents(src) == contents(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("skills", nargs="*")
    parser.add_argument("--copy", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        install(args.project, args.skills, args.copy, args.dry_run)
    except (ValueError, OSError) as error:
        parser.error(str(error))
