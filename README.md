# ![stampede](assets/stampede.webp)

I ran into a problem that almost every developer has faced-or is about to. In my day-to-day, I juggle a bunch of different models and harnesses: from frontier models by Anthropic, OpenAI, and Google, all the way to local and Chinese models I've been testing lately.

The complexity only scales up when you're working across multiple machines, different operating systems, and even VMs.

But the biggest headache is the skills... Every single day, Instagram and X try to sell me some "revolutionary" new skill that supposedly turns Opus into Tarantino and makes Fable run GTA 6 on a microwave.

That's why I built this repository. It's a collection of the skills I actually use every day, structured so that any machine, project, or agent can consistently produce clean, working code.
No more slop.

## My daily setup

<p>
  <a href="https://orca.dev/"><img src="assets/orca.png" width="48" height="48" alt="Orca IDE"></a>
  <a href="https://claude.com/product/claude-code"><img src="assets/claude.png" width="48" height="48" alt="Claude Code"></a>
  <a href="https://openai.com/codex/"><img src="assets/openai.png" width="48" height="48" alt="OpenAI Codex"></a>
  <a href="https://antigravity.google/docs/cli-overview"><img src="assets/gemini.png" width="48" height="48" alt="Gemini via agy"></a>
  <a href="https://github.com/"><img src="assets/github.png" width="48" height="48" alt="GitHub"></a>
  <a href="https://obsidian.md/"><img src="assets/obsidian.png" width="48" height="48" alt="Obsidian"></a>
</p>

I start my sessions in [Orca](https://orca.dev/) and switch between [Claude Code](https://claude.com/product/claude-code), [OpenAI Codex](https://openai.com/codex/) and [Gemini via `agy`](https://antigravity.google/docs/cli-overview). I track issues and PRs on [GitHub](https://github.com/) and keep decisions and open tasks in [Obsidian](https://obsidian.md/).

Each active PR gets its own worktree. I use [review-worktree](skills/review-worktree/SKILL.md) to set it up and [review-pr](skills/review-pr/SKILL.md) to check the exact commit. If the PR lands but still needs a mobile check, [update-obsidian](skills/update-obsidian/SKILL.md) keeps that task on my list.

## Start here

Pick a skill by the decision you need to make. For example, if a ticket is six weeks old, start with [evaluate-issue](skills/evaluate-issue/SKILL.md). If the fix already landed, you just saved yourself a branch.

Each folder works on its own. Open its `SKILL.md` in any agent or install selected skills in a project. The examples below are how I ask for them in Portuguese.

### Plan and build

| Skill | Try asking |
| --- | --- |
| [shape-feature](skills/shape-feature/SKILL.md) | Quero retomar uma sessão de estudo em outro aparelho. Qual é a menor entrega útil? |
| [evaluate-issue](skills/evaluate-issue/SKILL.md) | A issue 42 ainda faz sentido depois do último PR? |
| [write-prompt](skills/write-prompt/SKILL.md) | Transforma esse relato num prompt em inglês para a próxima sessão. |
| [implement-issue](skills/implement-issue/SKILL.md) | Implementa a 42 e prova que a sessão sobrevive ao recarregamento. |
| [orchestrate-issue](skills/orchestrate-issue/SKILL.md) | Divide o épico em PRs e identifica quais podem andar juntos. |

### Review and ship

| Skill | Try asking |
| --- | --- |
| [review-worktree](skills/review-worktree/SKILL.md) | Prepara o PR 87 em outra worktree sem mexer na minha branch. |
| [review-pr](skills/review-pr/SKILL.md) | Revisa o PR 87 e me mostra os comentários antes de publicar. |
| [resolve-pr](skills/resolve-pr/SKILL.md) | Confere os pedidos da revisão e corrige o que ainda procede. |
| [close-worktree](skills/close-worktree/SKILL.md) | O PR entrou por squash. Posso apagar a worktree? |
| [update-obsidian](skills/update-obsidian/SKILL.md) | Atualiza as pendências da equipe e separa o que ainda precisa de QA. |

### Investigate and verify

| Skill | Try asking |
| --- | --- |
| [debug-bug](skills/debug-bug/SKILL.md) | A navegação só quebra na volta e só no build de produção. Descobre por quê. |
| [qa-flow](skills/qa-flow/SKILL.md) | Testa o percurso do aluno no staging em desktop e a 390 px. |
| [check-migration](skills/check-migration/SKILL.md) | Duas migrations ficaram com a mesma versão. O que já rodou? |
| [measure-performance](skills/measure-performance/SKILL.md) | Quanto essa rota carrega no primeiro acesso e na navegação interna? |

### Research, data and contests

| Skill | Try asking |
| --- | --- |
| [verify-source](skills/verify-source/SKILL.md) | Confere se o nó preserva as exceções da tabela original. |
| [run-experiment](skills/run-experiment/SKILL.md) | Compara os dois modelos com a mesma divisão e explica os resultados inválidos. |
| [merge-labels](skills/merge-labels/SKILL.md) | Junta as rotulagens e separa os clipes que duas pessoas editaram. |
| [stress-solution](skills/stress-solution/SKILL.md) | Acha o menor contraexemplo comparando a solução com força bruta. |

## Install in a project

Run these commands from this checkout with Python 3.9 or later. Replace `../my-project` with an existing project directory. Use `.` for this checkout.

```sh
python3 scripts/install.py ../my-project review-pr qa-flow --dry-run
python3 scripts/install.py ../my-project review-pr qa-flow
```

Omit the names to install the full set. The installer links individual folders into [Codex](https://developers.openai.com/codex/skills/) and [Gemini CLI](https://geminicli.com/docs/cli/skills/) discovery under `.agents/skills` and [Claude Code](https://code.claude.com/docs/en/skills) discovery under `.claude/skills`. Restart the session and try `$review-pr` in Codex or `/review-pr` in Claude Code.

Links follow edits in this checkout. Keep them local since they point to this machine. Use `--copy` for a standalone snapshot or when links are unavailable. On Windows use `py -3` in place of `python3`. The installer stops before writing if a selected skill differs at the destination. Review any local edits before replacing a copy. To uninstall, remove only the individual links or copies you installed.

The installer leaves project instructions, Git hooks and global settings alone. In other projects, carry over the writing and authorship rules from [AGENTS.md](AGENTS.md) if you want the same conventions.

### Using Orca worktrees

Install into the checkout where you start the session. Local links in one worktree do not travel with Git. For repeated use, run the installer from a stable stampede checkout as part of your project's [Orca worktree setup](https://orca.dev/docs/model/worktrees). Check for existing project skills before adding names.

For Orca operations, use the IDE's bundled `orca-cli` skill. The examples assume the macOS command `orca`. Follow the installed guide for your platform and host. The separate [Orca Security catalog](https://github.com/orcasecurity/orca-skills) covers cloud security. Its scanner and MCP server are independent of the IDE.

## Maintain this library

Edit the canonical files in `skills/`. Keep a skill when it changes a decision you can test. Run the checks from the repository root.

```sh
python3 scripts/check.py
python3 -m unittest discover -s tests
```

For a fresh clone, check `git config --get core.hooksPath` and your existing hooks first. If you have no custom hooks, enable the local commit check with `git config --local core.hooksPath .githooks`. It checks the proposed message and staged snapshot for attribution tags and forbidden punctuation. It also checks skill headers and catalog links. This setting belongs to the clone.

## Where the ideas came from

- [Matt Pocock's skills](https://github.com/mattpocock/skills) inspired the design questions and tests that follow one behavior at a time.
- [Garry Tan's gstack](https://github.com/garrytan/gstack) inspired the separation of review, browser QA and delivery evidence.
- [Cursor's pstack](https://github.com/cursor/plugins/tree/main/pstack) inspired the handoffs, independent checks and performance experiments.
- [Andrej Karpathy Skills](https://github.com/multica-ai/andrej-karpathy-skills) inspired the focus on explicit assumptions, small changes and verifiable outcomes.
