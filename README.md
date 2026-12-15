# ![stampede](assets/stampede.webp)

<p align="center">
  <a href="#skills"><img src="https://img.shields.io/badge/skills-19-d4ff00?style=flat-square&labelColor=24272b" alt="19 skills"></a>
  <a href="docs/guide/01-setup.md#install-skills-in-a-project"><img src="https://img.shields.io/badge/works_with-4_agents-d4ff00?style=flat-square&labelColor=24272b" alt="Works with 4 agents"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-d4ff00?style=flat-square&labelColor=24272b" alt="MIT license"></a>
</p>

I ran into a problem that almost every developer has faced-or is about to. In my day-to-day, I juggle a bunch of different models and harnesses: from frontier models by Anthropic, OpenAI, and Google, all the way to local and Chinese models I've been testing lately.

The complexity only scales up when you're working across multiple machines, different operating systems, and even VMs.

But the biggest headache is the skills... Every single day, Instagram and X try to sell me some "revolutionary" new skill that supposedly turns Opus into Tarantino and makes Fable run GTA 6 on a microwave.

That's why I built this repository. It's a collection of the skills I actually use every day, structured so that any machine, project, or agent can consistently produce clean, working code.
No more slop.

## Start here

Use [`/stampede`](skills/stampede/SKILL.md) and describe what you want to know or change.

```text
/stampede Did the latest PR fix issue #42? Check main and show me the evidence.
```

The agent picks a skill, tells you why and follows its instructions. Here it uses [evaluate-issue](skills/evaluate-issue/SKILL.md) to check what landed on main. Ask it to review the same PR for regressions and it picks [review-pr](skills/review-pr/SKILL.md) instead.

[See how routing works](docs/guide/routing.md) or [follow a study timer bug](docs/guide/README.md) from issue to review.

## Install

You can just send your agent [this GitHub link](https://github.com/GabrielCFormiga/stampede) and ask it to download Stampede for you.

From this checkout, run the installer with Python 3.9 or later. Replace `../my-project` with an existing project directory.

```sh
python3 scripts/install.py ../my-project
```

Start a new session in that project. Use `/stampede` in Claude Code or Antigravity CLI, `$stampede` in Codex, or ask Gemini CLI to use the stampede skill. See [setup](docs/guide/01-setup.md) for a preview, selected skills, Windows and worktrees.

Check an existing installation without changing it with `python3 scripts/install.py ../my-project --diagnose`.

## My daily setup

<p>
  <a href="https://orca.dev/"><img src="assets/orca.png" width="48" height="48" alt="Orca IDE"></a>
  <a href="https://claude.com/product/claude-code"><img src="assets/claude.png" width="48" height="48" alt="Claude Code"></a>
  <a href="https://openai.com/codex/"><img src="assets/openai.png" width="48" height="48" alt="OpenAI Codex"></a>
  <a href="https://antigravity.google/docs/cli-overview"><img src="assets/gemini.png" width="48" height="48" alt="Gemini via agy"></a>
  <a href="https://github.com/"><img src="assets/github.png" width="48" height="48" alt="GitHub"></a>
  <a href="https://obsidian.md/"><img src="assets/obsidian.png" width="48" height="48" alt="Obsidian"></a>
</p>

I start in Orca and switch between Claude Code, Codex and Gemini via `agy`. Each active GitHub PR gets its own worktree. If a fix lands but still needs a mobile check, I keep that task open in Obsidian. [Here's how I review a PR](docs/guide/05-review.md).

## Skills

Use any prompt below with `/stampede` or call the linked skill directly.

<details>
<summary>Plan and build</summary>

| Skill | Try asking |
| --- | --- |
| [shape-feature](skills/shape-feature/SKILL.md) | I want to resume a study session on another device. What's the smallest useful change? |
| [evaluate-issue](skills/evaluate-issue/SKILL.md) | Check issue #42 against main and list the criteria we can verify. |
| [write-prompt](skills/write-prompt/SKILL.md) | Turn these notes into a prompt I can use in the next session. |
| [implement-issue](skills/implement-issue/SKILL.md) | Implement issue #42 and show that the timer keeps its deadline after a reload. |
| [orchestrate-issue](skills/orchestrate-issue/SKILL.md) | Coordinate this epic and hand off the remaining work per checkout. |

</details>

<details>
<summary>Review and ship</summary>

| Skill | Try asking |
| --- | --- |
| [review-worktree](skills/review-worktree/SKILL.md) | Set up a separate worktree for PR #87 without switching my branch. |
| [review-pr](skills/review-pr/SKILL.md) | Can we merge PR #87? Check the current head and stop at the verdict. |
| [resolve-pr](skills/resolve-pr/SKILL.md) | Check the review comments and fix the issues that still apply. |
| [close-worktree](skills/close-worktree/SKILL.md) | Prepare this worktree for removal after the squash merge. If only this Codex session remains, mark it Only after exit in Orca. Leave it in place. |
| [update-obsidian](skills/update-obsidian/SKILL.md) | Update the team's task list in Obsidian and flag anything that still needs QA. |

</details>

<details>
<summary>Investigate and verify</summary>

| Skill | Try asking |
| --- | --- |
| [debug-bug](skills/debug-bug/SKILL.md) | Navigation breaks only when I go back in a production build. Find out why. |
| [qa-flow](skills/qa-flow/SKILL.md) | Test the student flow on staging at desktop width and again at 390 px. |
| [check-migration](skills/check-migration/SKILL.md) | Two migrations have the same version. Which one ran on staging? |
| [measure-performance](skills/measure-performance/SKILL.md) | How much data does this route load on a direct visit versus in-app navigation? |

</details>

<details>
<summary>Research, data and contests</summary>

| Skill | Try asking |
| --- | --- |
| [verify-source](skills/verify-source/SKILL.md) | Check whether this node preserves the exceptions in the original table. |
| [run-experiment](skills/run-experiment/SKILL.md) | Compare both models on the same data split and explain any invalid outputs. |
| [merge-labels](skills/merge-labels/SKILL.md) | Merge the annotations and flag clips that two people edited. |
| [stress-solution](skills/stress-solution/SKILL.md) | Compare my solution with brute force and find the smallest counterexample. |

</details>

Adding a skill? See [how to test and maintain the library](docs/guide/07-maintenance.md).

## Where the ideas came from

- [Matt Pocock's skills](https://github.com/mattpocock/skills) inspired the design questions and tests that follow one behavior at a time.
- [Garry Tan's gstack](https://github.com/garrytan/gstack) inspired the separation of review, browser QA and delivery evidence.
- [Cursor's pstack](https://github.com/cursor/plugins/tree/main/pstack) inspired the handoffs, independent checks and performance experiments.
- [Andrej Karpathy Skills](https://github.com/multica-ai/andrej-karpathy-skills) inspired the focus on explicit assumptions, small changes and verifiable outcomes.
