# Set up stampede

To try the router without installation or tracker access, ask an agent in this checkout to read [skills/stampede/SKILL.md](../../skills/stampede/SKILL.md) and answer "Which skill would check whether issue #42 still needs work?" Expect `evaluate-issue` and a reason.

## Install skills in a project

From the stampede checkout, use Python 3.9 or later. Replace `../my-project` with an existing project directory. Use `.` for stampede itself. On Windows, substitute `py -3` for `python3`.

```sh
python3 scripts/install.py ../my-project --dry-run
python3 scripts/install.py ../my-project
```

The first command previews the destinations. The second installs the router and all its workflows. Each skill appears in two places.

| Agent | Project directory | Start your prompt with |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/stampede` |
| [Antigravity CLI](https://antigravity.google/docs/skills/#antigravity-cli) (`agy`) | `.agents/skills/` | `/stampede` |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `$stampede` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/` | `Use the stampede skill.` |

The installer leaves project instructions, Git hooks and global settings alone. Start a new session in the target project. Try the same question with the prefix for your agent.

```text
/stampede Which skill would check whether issue #42 still needs work?
Just name the skill and explain why.
```

If the command is missing, check that `stampede/SKILL.md` opens in the discovery directory for your agent.

## Check an installation

Run this from the source checkout against the exact worktree where the agent starts.

```sh
python3 scripts/install.py ../my-project stampede close-worktree --diagnose
```

Omit both names to inspect the whole library. The report compares both discovery directories with the displayed source without writing. A `linked` folder follows this checkout. A `matching copy` has the same files now but needs a separate update later. A `different` entry can be an older version, a link elsewhere or a project customization. Review its contents before replacing anything. A `missing` entry needs installation in this worktree.

## Install a subset

For a project where you only review PRs and test user journeys, you can limit the installation.

```sh
python3 scripts/install.py ../my-project stampede review-pr qa-flow
```

Listing names installs only those folders. For example, this setup can run `review-pr` but will stop and suggest installing `evaluate-issue` if you ask whether a fix landed. This applies to both links and copies. Run the full install above to add the rest. You can also install individual skills without the router.

## Choose links or copies

Links follow edits in stampede. Keep them local and leave the source checkout in place. For a standalone snapshot or a machine without symlink support, add `--copy` to both commands on the first install.

Repeat the preview with the same names and flags after installation. Expect `0 destinations planned`. The installer never converts an existing link to a copy or an identical copy to a link. To switch modes, preserve any edits, remove only the affected entries from both discovery directories and rerun the installer with the desired flags.

If you see `Existing skill differs`, the installer stopped before writing. Compare the two folders before replacing anything. To uninstall, remove only the links or copies you installed in both directories.

## Use another worktree

Install into the checkout where you start the session. Local links stay in the original worktree. For repeated use, run the installer from a stable stampede checkout during [Orca worktree setup](https://orca.dev/docs/model/worktrees).

In Orca, use the IDE's bundled `orca-cli` skill for workspace operations. Examples in this library assume the macOS command `orca`. Follow the installed guide for your platform and host. Outside Orca, use ordinary Git and the project's own tools.

[Guide](README.md) | [How routing works](routing.md) | [Decide what to build](02-scope.md)
