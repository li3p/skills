---
name: ship
description: Validate a branch and draft a pull request description from real commits and diffs. Use when preparing a PR, checking branch readiness, or writing reviewer-facing release context.
---

# Ship

Prepare the current branch for pull request review.

## Workflow

1. Identify the base branch, current branch, commits ahead, and diff size.
2. Run the relevant test suite before drafting the PR when the command is clear.
   If tests fail, stop and report the failures first.
3. Inspect the actual diff, not only commit messages.
4. Flag branch hygiene issues:
   - very large diff
   - too many commits for review
   - generated files mixed with source changes
   - missing tests for behavior changes
   - debug artifacts or obvious preflight blockers
5. Draft the PR description.

## PR Description

Use this structure:

```markdown
## Summary

## Changes

## How to Test

## Risk Assessment

## Related Issues
```

Write for a reviewer who has not watched the implementation happen. Be specific
about user-visible behavior, data changes, public API changes, migrations,
performance-sensitive paths, rollout risks, and verification steps.

Do not create the pull request unless the user explicitly asks.
