# Database Schema Visualizer

Explore SQLite tables, columns and foreign keys in an interactive offline diagram.

## Quick start

Use Python 3.11+ from this directory. Only the standard library is required.

```sh
python main.py :demo: demo.html
python main.py library.sqlite library.html
```

Open the generated file locally. Drag cards by their headers. Click a table to emphasize related tables and select a target column reference to jump to its parent. Search by table or column name. Reset restores the original layout.

The demo uses an in-memory library schema. Real files open with SQLite read-only mode. Reports contain table names, column types and declared foreign keys. No record values are exported. Review schema names before sharing.

Only regular SQLite table metadata is targeted. Views, triggers, implicit relationships and indexes are omitted. Composite foreign keys appear as individual links. Use trusted databases.

## Tests

Run `python -m unittest -v` from this folder.

