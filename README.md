# STRATIGRAPHER

## Professional Archaeological Stratigraphy and Context Management System

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](#license)
[![Status](https://img.shields.io/badge/status-MVP-brightgreen)](#status)

STRATIGRAPHER is a Python application for recording archaeological contexts,
stratigraphic relationships, and finds. It provides validated data models, a
local SQLite database, command-line tools, a PySide6 desktop interface, Harris
Matrix visualization, and CSV and Excel exports.

## Status

STRATIGRAPHER is an MVP. Its core recording and export workflows are available;
the interface and data model can be extended as field requirements evolve.

## Features

### Data Models

- Pydantic v2 models for projects, sites, stratigraphic units (US/SU),
  stratigraphic relationships, and finds.
- Validation for identifiers, required fields, categories, and measurements.

### Database

- SQLite storage managed with SQLAlchemy 2.x.
- Repositories for stratigraphic units and finds.
- Database initialization through the CLI.

### Stratigraphy

- Directed NetworkX graph for stratigraphic units and relationships.
- Directed cycle detection and cycle listing.
- Topological ordering and DOT export.

### Harris Matrix

- Hierarchical visualization of stratigraphic relationships.
- PNG output through Matplotlib, with a fallback layout for cyclic graphs.

### CLI

- Initialize the database; add and list units and finds.
- Generate a Harris Matrix.
- Export units and finds to CSV or Excel.

### GUI

- PySide6 desktop interface with Stratigraphic Units, Finds, and Harris Matrix
  tabs.
- Add, refresh, and delete unit and find records.

### Exports

- CSV exports encoded as UTF-8.
- Excel workbooks with bold header rows.

## Screenshot

Add a GUI screenshot at `docs/screenshot_gui.png`:

![STRATIGRAPHER desktop interface](docs/screenshot_gui.png)

## Installation

Requires Python 3.10 or newer.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
```

For development tools:

```powershell
pip install -e ".[dev]"
```

Editable installation registers the `stratigrapher` command.

## Usage

Initialize the default database (`stratigrapher.db` in the current directory):

```text
stratigrapher init-db
```

Add a stratigraphic unit and a find:

```text
stratigrapher add-us --us-number 1000 --project-id PROJ-001 --site "Example Site" --description "Compact brown layer" --stratigraphic-type layer

stratigrapher add-find --find-number 1 --us-number 1000 --project-id PROJ-001 --material clay --category ceramic --description "Rim sherd"
```

List records and generate a Harris Matrix:

```text
stratigrapher list-us --project-id PROJ-001
stratigrapher list-finds --project-id PROJ-001
stratigrapher list-finds-by-us --us-number 1000 --project-id PROJ-001
stratigrapher harris --project-id PROJ-001 --output harris_matrix.png
```

Export records:

```text
stratigrapher export-us-csv --project-id PROJ-001 --output units.csv
stratigrapher export-finds-csv --project-id PROJ-001 --output finds.csv
stratigrapher export-us-excel --project-id PROJ-001 --output units.xlsx
stratigrapher export-finds-excel --project-id PROJ-001 --output finds.xlsx
```

Each command accepts `--database PATH` to use a database other than the default.
Run `stratigrapher COMMAND --help` for command-specific options.

Launch the GUI against the default database with:

```powershell
python -c "from pathlib import Path; from stratigrapher.interface.gui import run_app; raise SystemExit(run_app(Path('stratigrapher.db')))"
```

## Architecture

```text
src/stratigrapher/
├── database/       SQLAlchemy base, database models, connections, repositories
├── exports/        CSV and Excel export functions
├── interface/
│   ├── gui/        PySide6 application and main window
│   └── cli.py      argparse command-line interface
├── models/         Pydantic domain models
└── stratigraphy/   NetworkX graph and Harris Matrix rendering
```

See the [user guide](docs/user_guide.md) for workflows and the
[developer guide](docs/developer_guide.md) for implementation details.

## Technologies

- Python 3.10+
- Pydantic v2
- SQLAlchemy 2.x and SQLite
- NetworkX 3.x
- Matplotlib
- PySide6
- openpyxl

## Contributing

Contributions are welcome. For development, install the optional tools with
`pip install -e ".[dev]"`. Keep changes focused, add tests for new behavior,
run `ruff check src`, and describe the changes and verification in your pull
request.

## License

STRATIGRAPHER is distributed under the MIT License.

## Author

Tommaso Terragnoli, University of Cologne.
