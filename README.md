# Agent Skills

Reusable agent skills adapted from the Daily Dose of Data Science article
"10 Must-use Slash Commands in Claude Code".

This repository is structured for the open `npx skills` CLI. Each skill lives
under `skills/<skill-name>/SKILL.md` and can be installed into Claude Code,
Codex, or other supported agents.

## Install

List available skills:

```bash
npx skills add git@github.com:li3p/skills.git --list
```

Install all skills globally for Claude Code:

```bash
npx skills add git@github.com:li3p/skills.git --skill '*' -g -a claude-code
```

Install all skills globally for Codex:

```bash
npx skills add git@github.com:li3p/skills.git --skill '*' -g -a codex
```

Install one skill:

```bash
npx skills add git@github.com:li3p/skills.git --skill preflight -g -a claude-code
```

Update installed skills:

```bash
npx skills update -g
```

## First Batch

- `env-check`: validate a local development environment.
- `orient`: rebuild working context after a cleared or fresh session.
- `preflight`: scan staged changes before commit.
- `dissect`: review a file or module for structural risks.
- `testmatch`: generate tests that match existing project conventions.
- `explain-func`: add why-focused documentation to complex code.
- `refactor-safe`: refactor internals without changing public API.
- `ship`: validate a branch and draft a pull request description.
- `migrate-draft`: draft a reversible database migration.
- `debt-scan`: produce a prioritized technical debt report.
- `changelog`: generate human-readable changelog entries from git history.

## Notion (via [marknotion](https://github.com/li3p/marknotion))

These skills bridge code and Notion knowledge bases. They invoke the
`marknotion` CLI through `uvx`, so no install is needed — only a
`NOTION_TOKEN` environment variable and an integration connected to the
target pages.

- `notion-publish`: push a local Markdown file to a Notion page.
- `notion-pull`: export a Notion page to local Markdown.
- `notion-search`: find Notion pages or databases by query.

## K-12 Education

- `find-k12-standards`: find and verify authoritative U.S. K-12 academic
  standard codes through the Learning Commons Knowledge Graph. Semantic topic
  search requires a `LEARNING_COMMONS_API_KEY` from the
  [Learning Commons Platform](https://platform.learningcommons.org/).

Install it globally for Codex:

```bash
npx skills add git@github.com:li3p/skills.git --skill find-k12-standards -g -a codex
```

## Source

Inspired by:
https://www.dailydoseofds.com/p/10-must-use-slash-commands-in-claude-code/

The skills are rewritten as portable agent skills rather than copied verbatim
from the article.
