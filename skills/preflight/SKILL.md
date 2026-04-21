---
name: preflight
description: Scan staged changes before commit for debug artifacts, secrets, skipped tests, generated files, and obvious code smells. Use when preparing a commit or checking whether staged changes are clean.
---

# Preflight

Review staged changes and report issues that should be fixed before committing.

## Scope

Inspect staged diffs and staged file metadata. If relevant, also mention related
unstaged issues separately so the user can distinguish blockers from follow-up
work.

## Checks

Look for:

1. Debug output such as `console.log`, `print`, `pdb`, `breakpoint`, `debugger`,
   or verbose flags in production paths.
2. Focused or skipped tests such as `.only`, `.skip`, `pytest.mark.skip`, or
   commented-out test suites.
3. Hardcoded secrets, tokens, passwords, API keys, private keys, or connection
   strings.
4. `TODO`, `FIXME`, `HACK`, `XXX`, or unexplained suppressions.
5. Large binary files, generated files, dumps, lockfile surprises, or vendored
   artifacts.
6. Commented-out code blocks and dead imports.
7. Dev-only dependencies imported from production code paths.
8. Risky behavior changes without nearby tests.

## Output

If no issues are found, say the staged changes look clean.

If issues are found, group them as:

- `BLOCKER`: likely to break production, leak data, or poison the commit.
- `WARNING`: risky or likely unintended.
- `NOTE`: worth checking but not necessarily blocking.

For each item, include file path, line or diff context, and why it matters.
Report only. Do not edit files, unstage files, or commit.
