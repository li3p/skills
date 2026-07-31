---
name: find-k12-standards
description: Finds and verifies authoritative U.S. K-12 academic standard codes from the Learning Commons Knowledge Graph by concept keywords or exact statement code. Use when a user asks which Common Core, NGSS, state, ELA, math, science, social studies, or other U.S. K-12 standard matches a lesson topic or learning objective; when a workflow needs a verified statementCode or CASE UUID; or when Chinese or English topic keywords should be mapped to U.S. standards. Do not use for Chinese national curriculum standards or for creating a full lesson plan.
---

# Find K-12 Standards

Find candidate U.S. K-12 standards by topic, or verify an exact code, against the
Learning Commons Knowledge Graph. Return official codes and statements rather than
codes inferred from model memory.

## Scope

- Search standards from all 50 U.S. states and `Multi-State` frameworks such as
  Common Core and NGSS.
- Treat Chinese text as a query language only. Translate its teaching concept into
  concise English search terms; return the official English standard unchanged.
- Do not claim coverage of Chinese national or provincial curriculum standards.
- Treat semantic results as candidates ranked by similarity, not proof of alignment.

Read `references/learning-commons-api.md` when API configuration, valid filter values,
or response fields are needed.

## Resolve the request

1. Extract the topic or exact code, grade level, academic subject, and jurisdiction.
2. Default jurisdiction to `Multi-State` unless the user names a U.S. state.
3. Infer subject and grade when the request makes them clear. Ask one concise question
   only when a missing value would materially change the result. A state is normally
   required for social studies because frameworks are state-specific.
4. If the input is Chinese, translate the concept with education-specific terminology.
   Prefer a short phrase such as `add fractions with unlike denominators`, not a full
   translated sentence.

## Choose the lookup path

### Exact statement code

If a `find_standard_statement` Knowledge Graph tool is available, call it with the
exact `statementCode` and optional `jurisdiction`. This path does not require a local
API key.

Otherwise run:

```bash
python3 <skill-directory>/scripts/search_standards.py \
  --statement-code "3.NF.A.1" \
  --jurisdiction "Multi-State" \
  --format json
```

Code search is case-insensitive but exact. Never use partial-code matching.

### Topic keywords

Semantic keyword search requires `LEARNING_COMMONS_API_KEY` in the environment. Run:

```bash
python3 <skill-directory>/scripts/search_standards.py \
  --query "understand fractions as equal parts" \
  --subject "Mathematics" \
  --grade "3" \
  --jurisdiction "Multi-State" \
  --limit 5 \
  --format json
```

Use `--grade` more than once for a grade band. Keep the default normalized type
`Standard` so organizational groupings without codes do not crowd the results.

## Refine sparingly

- Make at most three semantic searches.
- If results miss the concept, replace broad words with the observable skill, content
  object, and operation students perform.
- If a Chinese query misses, try one alternate English education phrase.
- Do not broaden or change a user-specified state, subject, or grade silently.
- Do not invent a code when the source returns no suitable result.

## Return results

Return at most five candidates in descending API score. For each candidate include:

- `statementCode`
- jurisdiction
- official statement
- relevance score for semantic search
- `caseIdentifierUUID` when useful for downstream work

Name the results “候选课标” for semantic searches and “已核验课标” for exact-code
lookups. State the filters used. End with:

`Source: Learning Commons Knowledge Graph (CC BY 4.0).`

If the API supplies a more specific `attributionStatement`, preserve it in substantive
artifacts that reuse the standards data.

## Handle failures

- Missing key: explain that semantic search needs `LEARNING_COMMONS_API_KEY` and point
  to the Learning Commons Platform; do not request that the key be pasted into chat.
- HTTP 401/403: report that the configured key is missing or invalid.
- HTTP 422: correct the filter to an exact supported enum value.
- No relevant result: say so and suggest a narrower concept or correct state/grade.
- Network failure: report that lookup could not be verified; do not substitute an
  unverified code.
