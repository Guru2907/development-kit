---
name: db-model-migration
description: Use when adding or changing a database table, column, relationship or index - the user says "add a model", "add a column", "create the table for X", "write a migration", "change the schema". Writes the SQLAlchemy model with its Alembic migration (or the Mongoose schema), checks indexes and nullable fields, and never drops data without asking.
---

# Change the database schema

A schema change is a model change plus a migration, made together, with the data that already exists kept safe.

## 1. Detect the stack

- **SQLAlchemy + Alembic** (an `alembic/` folder or `alembic.ini`): follow sections 2 to 5.
- **SQLAlchemy without Alembic:** say so and ask whether to set Alembic up first. Do not rely on `create_all` for a database that already has data.
- **Mongoose:** follow section 6.

Read two existing models first and copy their conventions: base class, naming, timestamp columns, how relationships are declared, sync or async.

## 2. Design the change

State the change in a few lines before writing it:

- Table and column names, types, and which columns may be null.
- Relationships and what happens on delete (cascade, set null, or restrict).
- Uniqueness rules.
- Whether the table already holds data. Ask if you cannot tell.

Check each of these and say what you decided:

| Check | Rule |
|---|---|
| Nullable | A column is `nullable=False` unless missing data is a real state. A new non-null column on a table with rows needs a `server_default` or a backfill step, or the migration fails |
| Indexes | Index every foreign key, and every column used in `WHERE`, `JOIN` or `ORDER BY` on a table that will grow. Use a composite index when queries filter on two columns together |
| Uniqueness | Enforce it in the database with a unique constraint, not only in code |
| Ownership | A user-owned table has an indexed, non-null foreign key to the user |
| Types | Money as `Numeric`, never float. Timestamps timezone-aware. Fixed sets as a checked string or an enum |
| Lengths | Give `String` columns a length that matches the validation in the schema |

## 3. Write the model

Use the SQLAlchemy 2 style the project already uses (`Mapped[...]` and `mapped_column(...)` in current projects). Put indexes and constraints on the model so autogenerate sees them.

## 4. Write the migration

1. Make sure the database is at the latest revision: `alembic current` against `alembic heads`.
2. Generate: `alembic revision --autogenerate -m "<what changed>"`.
3. **Read the generated file.** Autogenerate misses or gets wrong: column and table renames (it emits a drop and an add, which loses data), changes to a `server_default`, some type changes, and enum changes on PostgreSQL. Fix the file by hand.
4. Check `downgrade()` reverses `upgrade()`.
5. Give the constraint and index names explicitly if the project does.

## 5. Never lose data without a yes

Stop and ask before writing any migration that would:

- Drop a table or a column.
- Rename a table or column (write it as `op.alter_column(..., new_column_name=...)` or `op.rename_table`, never drop and add).
- Change a column's type, shorten a length, or make a nullable column non-null.
- Add a unique constraint to a column that may already hold duplicates.
- Delete or rewrite rows.

When asking, say which rows are affected and what would be lost. For a change on a live database, propose the safe sequence: add the new column as nullable, backfill, switch the code, then tighten or drop in a later migration.

SQLite cannot alter most constraints in place. If the project runs migrations on SQLite, use Alembic's batch mode (`with op.batch_alter_table(...)`) or the project's existing setting for it.

Then verify:

- `alembic upgrade head` on the development database.
- `alembic downgrade -1` then `alembic upgrade head` again, to prove both directions work. Do this only on a local or test database, never production.
- Run the test suite.

## 6. Mongoose

- Declare `required`, `default`, `enum`, `minlength`/`maxlength`, `trim` and `unique` on the schema. Turn on `timestamps`.
- Declare indexes on the schema for every field used to query or sort, and compound indexes for fields queried together. A user-owned collection indexes its owner field.
- `unique: true` builds an index; it does not validate. Handle the duplicate-key error (code 11000) and return 409.
- Changing a schema does not change documents already stored. If old documents lack a new required field, write a one-off migration script and show it to the user before running it. Never run a script that deletes or rewrites documents without a yes.
- Building a unique index fails if duplicates already exist. Check first.

## 7. Report

Give: the model and migration files, the checks from the table in section 2 with the decision for each, the commands run and their real results, and anything waiting on the user. Never report a migration as tested if it was only generated.
