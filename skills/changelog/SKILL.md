---
name: changelog
description: Generate human-readable changelog entries from git history and diffs. Use when preparing release notes, summarizing commits since a tag, or translating implementation commits into user-facing changes.
---

# Changelog

Generate a changelog entry for: `$ARGUMENTS`

If no range is provided, infer a sensible range from the most recent tag or the
recent commit history.

## Workflow

1. Identify the commit range.
2. Read commit messages and inspect diffs when a message is ambiguous.
3. Ignore pure formatting, refactors, test-only changes, and internal churn
   unless they affect user-visible behavior or operational risk.
4. Group entries into conventional sections:
   - Added
   - Changed
   - Fixed
   - Removed
   - Security
   - Infrastructure
5. Write entries in user-facing language.

## Output

Use this format:

```markdown
## [version or range] - YYYY-MM-DD

### Added
- ...

### Changed
- ...

### Fixed
- ...
```

Include short commit hashes when helpful for traceability. Do not commit or edit
files unless the user asks to update a changelog file.
