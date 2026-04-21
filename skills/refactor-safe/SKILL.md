---
name: refactor-safe
description: Refactor internal implementation without changing public API or behavior. Use when improving structure, readability, duplication, or complexity while preserving exported signatures, return shapes, errors, and tests.
---

# Refactor Safe

Refactor the internals of: `$ARGUMENTS`

## Hard Constraints

- Preserve exported names, signatures, types, and return shapes.
- Preserve public routes, CLI flags, schemas, events, and config keys.
- Preserve error messages and edge-case behavior unless the user explicitly
  approves a behavior change.
- Do not add dependencies.
- Do not mix unrelated cleanup into the refactor.
- Do not rewrite working code into a different architecture without a clear
  local pattern and user need.

## Preferred Improvements

Use small, local changes:

- extract private helpers for repeated or nested logic
- simplify branches with clear guard clauses
- name intermediate values when it reduces mental load
- isolate validation, transformation, side effects, and formatting
- remove unreachable code only when clearly proven
- replace magic literals with local constants when it clarifies intent

## Verification

After editing, verify:

1. Public API is unchanged.
2. Existing tests still represent the same behavior.
3. No new dependencies or broad file churn were introduced.
4. The refactor is easier to review than the original.

Run the relevant tests when feasible. Summarize what changed and what was
verified.
