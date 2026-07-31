# Learning Commons Academic Standards API

Use this reference for API configuration, filters, and response interpretation.
The details below were verified against the public documentation on 2026-07-31.

## Coverage and limits

- Source data: CASE Network 2 academic standards from all 50 U.S. states.
- Grades: PK-K-12.
- Subjects: Mathematics, English Language Arts, Science, Social Studies, and Other.
- `Multi-State` includes shared frameworks such as Common Core and NGSS.
- The dataset does not contain Chinese national curriculum standards.
- Standards data is CC BY 4.0. Preserve the returned attribution statement in
  substantive artifacts.

## Authentication

Create an API key in the
[Learning Commons Platform](https://platform.learningcommons.org/) and store it outside
the repository:

```bash
export LEARNING_COMMONS_API_KEY="your_api_key_here"
```

Never place the key in `SKILL.md`, source control, command arguments, or chat.

## Search endpoint

Base URL:

`https://api.learningcommons.org/knowledge-graph/v0`

Endpoint:

`GET /academic-standards/search`

Header:

`x-api-key: <key>`

Supply exactly one search mode:

- `query`: semantic search over official standard descriptions, maximum 500 characters.
- `statementCode`: case-insensitive exact code match, maximum 50 characters.

Optional filters:

- `gradeLevel`: `PK`, `K`, or `1` through `12`; repeat the parameter for multiple grades.
- `academicSubject`: `English Language Arts`, `Mathematics`, `Science`,
  `Social Studies`, or `Other`.
- `normalizedStatementType`: `Standard`, `Standard Grouping`, or `Other`.
- `jurisdiction`: exact U.S. state/territory name or `Multi-State`.
- `limit`: 1 through 50; default 5.

The API defaults jurisdiction to `Multi-State`. Explicitly pass it so the result scope is
visible and reproducible.

## Search result fields

Each result can include:

- `caseIdentifierUUID`: stable CASE Network identifier.
- `statementCode`: official code; can be null for structural groupings.
- `description`: official standard statement.
- `jurisdiction`: framework jurisdiction.
- `score`: vector similarity from 0 to 1 for semantic search, or 1.0 for exact code.
- `author`, `provider`, `license`, and `attributionStatement`.

Do not interpret semantic score as an alignment guarantee. Compare the official statement
with the user's intended learning objective.

## Connected Knowledge Graph tool

When available, `find_standard_statement(statementCode, jurisdiction?)` verifies a known
code without requiring a local API key. It does not perform keyword semantic search.

## Examples

Find Common Core grade 3 mathematics standards related to equal-part fractions:

```bash
python3 scripts/search_standards.py \
  --query "understand fractions as equal parts" \
  --subject "Mathematics" \
  --grade "3" \
  --jurisdiction "Multi-State"
```

Find a California science code from a teaching concept:

```bash
python3 scripts/search_standards.py \
  --query "use evidence to explain photosynthesis" \
  --subject "Science" \
  --grade "5" \
  --jurisdiction "California"
```

Verify an exact code:

```bash
python3 scripts/search_standards.py \
  --statement-code "3.NF.A.1" \
  --jurisdiction "Multi-State"
```

## Primary documentation

- [Search standards](https://docs.learningcommons.org/api-reference/academic-standards/search-standards)
- [Academic Standards graph reference](https://docs.learningcommons.org/knowledge-graph/graph-reference/academic-standards)
- [Academic Standards dataset](https://docs.learningcommons.org/knowledge-graph/datasets/academic-standards)
