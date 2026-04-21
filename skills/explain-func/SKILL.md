---
name: explain-func
description: Add why-focused documentation to complex functions or code blocks. Use when the user asks to document dense logic, explain invariants, or add comments that help maintainers understand design intent.
---

# Explain Function

Document the target function or code block: `$ARGUMENTS`

## Documentation Rules

Write comments that explain why the code is shaped this way, not what each line
does.

Document:

- non-obvious design choices
- invariants that future changes must preserve
- ordering constraints
- upstream or downstream limitations
- performance, compatibility, or data correctness tradeoffs
- gotchas that are not clear from reading the code

Avoid comments that simply restate code behavior.

## Output

Add an appropriate docstring or documentation header with:

- purpose
- parameters and expected shapes
- return value
- errors or exceptional cases
- a short example only when usage is not obvious

Add inline comments only at points where a maintainer would otherwise need to
reverse-engineer the reason for the implementation. Keep comments short and
close to the code they clarify.

Do not change runtime logic.
