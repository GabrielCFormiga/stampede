# Working in stampede

This is a portable collection of workflows. Keep one canonical folder per skill under `skills/`. Treat copies in tool discovery directories as generated files. Read the relevant skill directly when discovery is unavailable.

## Orca workspaces

In Orca, use the IDE's bundled `orca-cli` skill for workspace operations. Confirm the workspace, host, checkout and Git revision before acting. Prefer the session already assigned to the task. Keep machine specific identifiers out of the repository. Outside Orca, keep workflows usable with ordinary Git and the project's own tools.

## Writing and authorship

- Talk to the user in Brazilian Portuguese. Write repository content in English. Preserve exact user prompts and UI strings in their original language when needed.
- Never add AI signatures, model credits, generator badges, robot icons or automated coauthor trailers to commits, PRs, reviews, issues, code or documentation. Keep the configured Git identity. Never override authorship or claim checks you did not run.
- Avoid em dashes, en dashes, semicolons, middle dots and decorative dot separators in all writing, including headings, labels, commit bodies and examples. Use short sentences or lists. Keep ordinary hyphens in names and required syntax.
- Keep the author's opening in the README. Preserve local edits. Only commit, push or publish within the user's request. Never bypass hooks.

## Changing a skill

Read the nearest example and identify the decision that the new guidance changes. Prefer extending an existing workflow when the trigger and outcome match. Keep machine paths, personal notes, credentials, team names and transient operational details out of this library.

Use a lowercase hyphenated folder with a matching YAML name and a single quoted description. Include a realistic trigger, observable evidence and a stopping point. Make each skill usable on its own. Add its link and a concrete request to the README.

Test a realistic request and a nearby case that should take a different path. Use disposable fixtures for writes. Run `python3 scripts/check.py` and `python3 -m unittest discover -s tests`. Inspect new files as well as the tracked diff. Report any untested integrations.
