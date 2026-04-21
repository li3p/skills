---
name: orient
description: Rebuild working context for the current repository. Use after clearing context, opening an old branch, resuming work, or when the user asks what state the repo is in.
---

# Orient

Load the current working state and summarize what appears to be happening.

## Workflow

1. Inspect git status, current branch, and upstream relation.
2. Review staged and unstaged diffs.
3. Review recent commits on the branch and recent commits on the base branch.
4. Identify changed files and read the files that explain the work.
5. Search modified files for `TODO`, `FIXME`, `HACK`, `XXX`, debug code, and
   incomplete tests.
6. Infer the most likely goal of the branch from changes and commit messages.

## Output

Provide a concise working-state brief:

- Current branch and whether it is ahead, behind, or diverged.
- What the user appears to be working on.
- Important files changed.
- Staged vs unstaged state.
- Incomplete work or suspicious artifacts.
- The most useful next action.

Do not modify files.
