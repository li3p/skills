---
name: migrate-draft
description: Draft a reversible database migration that follows existing project conventions. Use when adding, changing, renaming, indexing, or removing database schema elements.
---

# Migrate Draft

Draft a database migration for: `$ARGUMENTS`

## Workflow

1. Identify the migration system:
   - Alembic
   - Rails
   - Prisma
   - Drizzle
   - Knex
   - TypeORM
   - raw SQL
   - another local convention
2. Read representative existing migrations to learn naming, directory layout,
   up/down style, transaction behavior, and index naming.
3. Inspect nearby model, schema, repository, and application code to infer the
   data shape the migration must support.
4. Draft the migration using the local pattern.

## Requirements

- Include rollback logic when the migration system supports it.
- Make rollback the inverse of the forward migration.
- For non-null columns, provide a safe default or multi-step backfill plan.
- For destructive changes, call out data loss clearly.
- For indexes and constraints, follow local naming conventions.
- For renames, consider foreign keys, indexes, references, and compatibility
  with already-deployed application code.

## Safety Checklist

Include a checklist covering:

- estimated affected row count
- table lock risk
- backwards compatibility with current app code
- whether deploy and migration can be separated
- what happens if migration fails halfway through
- rollback limits and data loss risks

Create the migration file only when the user asked for implementation. If the
user asked for a draft, output the proposed file content and safety notes.
