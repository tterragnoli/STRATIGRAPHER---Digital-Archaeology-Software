# STRATIGRAPHER Developer Guide

## Project Structure

The package uses a `src/` layout:

```text
src/stratigrapher/
├── database/
│   ├── base.py
│   ├── connection.py
│   ├── models.py
│   └── repository.py
├── exports/
│   ├── csv_export.py
│   └── excel_export.py
├── interface/
│   ├── gui/
│   │   ├── app.py
│   │   └── main_window.py
│   └── cli.py
├── models/
│   ├── find.py
│   ├── project.py
│   ├── site.py
│   ├── stratigraphic_relationship.py
│   └── stratigraphic_unit.py
└── stratigraphy/
    ├── harris_matrix.py
    └── stratigraphic_graph.py
```

The root `README.md` and `docs/` contain project and user documentation.

## Architecture Overview

- **Pydantic models** define validated application data.
- **SQLAlchemy models** map persisted records to SQLite tables.
- **Repositories** provide database operations for units and finds.
- **Stratigraphy services** construct directed graphs and render Harris
  Matrices.
- **Interfaces** expose workflows through argparse and PySide6.
- **Export functions** serialize database records to CSV and Excel.

The layers are intentionally separate: interfaces call repositories and
services, while database records and Pydantic models handle persistence and
validation respectively.

## Data Models

- `StratigraphicUnit` describes a US/SU, its type, composition, measurements,
  excavation details, and interpretation.
- `StratigraphicRelationship` stores a directed relationship between two
  different US/SU numbers. Its inverse type is available from the model.
- `Project` and `Site` represent project and site metadata.
- `Find` describes an archaeological find, including its material category and
  associated US/SU number.

Enums constrain stratigraphic unit types, relationship types, and find
categories. Required identifiers and descriptions are validated by Pydantic.

## Database Schema

`Base` is the SQLAlchemy declarative base. The current mapped tables are:

- `stratigraphic_units`: unit number, project and site identifiers, description,
  type, optional field observations, excavation metadata, and notes.
- `stratigraphic_relationships`: source and target US/SU numbers, relationship
  type, and optional notes.
- `finds`: find and US/SU numbers, project, material, category, description,
  measurements, chronology, storage location, and notes.

`create_db_engine`, `create_session_factory`, and `init_db` are in
`database/connection.py`. `init_db` calls SQLAlchemy `metadata.create_all` to
create missing tables; it does not migrate existing schemas. Unit and find CRUD
operations are provided by `StratigraphicUnitRepository` and `FindRepository`.

## Stratigraphic Graph

`StratigraphicGraph` wraps a NetworkX `DiGraph`. Units are nodes and
relationships become directed edges carrying a relationship type. The graph
provides cycle detection, cycle enumeration, topological ordering, counts, and
DOT output. Adding a relationship also adds its endpoint nodes as needed.

## Harris Matrix Generation

`HarrisMatrix` positions acyclic graphs by topological level and draws the
result with Matplotlib. The direction convention places later units above
earlier units. If the graph contains a cycle, rendering falls back to a
deterministic spring layout. `draw()` saves a PNG to the requested path and
rejects an empty graph.

## CLI Architecture

The argparse interface is implemented in `interface/cli.py`; the console
command is registered in `pyproject.toml`. `python -m stratigrapher` delegates
to the same `main()` function.

Commands include:

- `init-db`
- `add-us`, `list-us`
- `add-find`, `list-finds`, `list-finds-by-us`
- `harris`
- `export-us-csv`, `export-finds-csv`
- `export-us-excel`, `export-finds-excel`

Commands that read or write project data accept `--project-id`. The database
defaults to `stratigrapher.db` in the current directory and can be overridden
with `--database PATH`.

## GUI Architecture

`interface/gui/app.py` defines `run_app(db_path)`, which creates or reuses a
`QApplication`, opens `MainWindow`, and starts the event loop.
`interface/gui/main_window.py` builds the three tabs, uses the repositories for
unit and find creation, and displays a generated Harris Matrix. Database
sessions are scoped to individual operations; the engine is disposed when the
window closes.

## Testing

Install development tools and run the test and lint commands from the project
root:

```powershell
pip install -e ".[dev]"
python -m pytest
ruff check src
```

Place automated tests under `tests/`. Tests for database operations should use
a temporary SQLite database; GUI tests can use Qt's offscreen platform where
available. The current repository does not yet contain tracked test modules,
so pytest may report that no tests were collected until tests are added.

## Contributing

1. Create a focused branch for the change.
2. Keep changes consistent with the existing module boundaries and typing
   conventions.
3. Add or update tests for behavior changes.
4. Run the relevant tests and `ruff check src`.
5. Submit a pull request describing the change, its rationale, and verification.

Avoid silently discarding data or hiding database and validation errors.
