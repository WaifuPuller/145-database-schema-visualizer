# Database Schema Visualizer

Generate a **self-contained, offline HTML** map of SQLite tables, columns and declared foreign keys. Interact with table cards, search column names, follow relationship references and drag cards without uploading database contents.

## Requirements and quick start

Python 3.11+ and the standard library (SQLite support required).

```sh
python main.py :demo: demo.html
python main.py library.sqlite library.html
python -m unittest -v
```

Output files must **not already exist**. Open the generated HTML in a modern browser; no server is needed. `:demo:` creates the bundled synthetic library schema in memory. Real SQLite databases open in read-only mode. The tool exports table names, column names/types and declared foreign keys, **not row contents**. Schema identifiers may still be sensitive, so inspect files before sharing.

## Features

Search by table or column, click a table to highlight neighbors, or follow a foreign-key reference to its parent table. Drag cards by their headings; focus a heading with Tab, use Enter to highlight neighbors and arrow keys to move a card. Reset restores the responsive layout. Lines show declared relationships; a labeled `table.column` link is more reliable than crossing edges in a large schema.

Included support: SQLite regular tables; `pragma_table_xinfo` includes generated columns; `pragma_foreign_key_list` retrieves declared foreign keys, with ASCII-insensitive table-name matching. The generated view does not show indexes, views, triggers, implicit relationships or data rows. Composite foreign keys are displayed as individual links.

## Architecture

```mermaid
flowchart TD
    A[CLI SQLite path or :demo:] --> B{Demo?}
    B -- Yes --> C[In-memory SQLite plus sample.sql]
    B -- No --> D[Read-only SQLite connection]
    C --> E[Read sqlite_schema and PRAGMA metadata]
    D --> E
    E --> F[Canonicalize foreign-key targets]
    F --> G[Escape JSON for inline script]
    G --> H[Render diagram.html template]
    H --> I[Write new offline HTML exclusively]
    I --> J[Browser cards, search, dragging and SVG links]
```

`main.py` reads metadata and embeds it into the `diagram.html` template; `sample.sql` supplies the synthetic demo; `test_cli.py` verifies schema extraction, escaping, generated columns and non-overwrite behavior.

## Security and limitations

Use trusted database files. The HTML contains schema metadata but no record values. SQLite `PRAGMA trusted_schema=OFF` is applied before introspection. Schema text is serialized as JSON and `<` is escaped before embedding inside a script. Output is generated with exclusive creation; choose another filename instead of overwriting. Interactive diagrams are client-only, with no cloud sync.

Large databases with many tables or foreign keys can produce substantial browser work; relationship lines may overlap and card positioning isn't an optimized graph layout. Test keyboard navigation and touch behavior in the target browser. Use the labeled references when the relationship lines are ambiguous.

## Screenshot

<details>
<summary>Library schema on a narrow screen</summary>

![Authors, books and loans stacked with foreign key links](mobile.png)
</details>

## Tests

```sh
python -m unittest -v
```

The suite exercises metadata correctness, no row-value export, inline script escaping, generated columns, reserved identifier names and refusal to overwrite HTML. Browser interaction is not covered.

## License

[MIT](LICENSE).
