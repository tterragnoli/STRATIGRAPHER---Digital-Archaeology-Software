# STRATIGRAPHER User Guide

## Introduction

STRATIGRAPHER supports archaeological recording of projects, sites,
stratigraphic units (US/SU), stratigraphic relationships, and finds. Records are
stored in a local SQLite database. The application provides CLI and desktop
workflows, Harris Matrix visualization, and CSV/Excel exports.

## Installation

Install Python 3.10 or newer. From the project root, create and activate a
virtual environment, then install STRATIGRAPHER:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
```

The editable install provides the `stratigrapher` command. The database defaults
to `stratigrapher.db` in the current working directory. Supply `--database PATH`
to a command to use another SQLite file.

## Quick Start: CLI

Initialize the database:

```text
stratigrapher init-db
```

Add a stratigraphic unit:

```text
stratigrapher add-us --us-number 1000 --project-id PROJ-001 --site "Example Site" --description "Compact brown layer" --stratigraphic-type layer
```

Add a find:

```text
stratigrapher add-find --find-number 1 --us-number 1000 --project-id PROJ-001 --material clay --category ceramic --description "Rim sherd"
```

List project data:

```text
stratigrapher list-us --project-id PROJ-001
stratigrapher list-finds --project-id PROJ-001
stratigrapher list-finds-by-us --us-number 1000 --project-id PROJ-001
```

Use `stratigrapher COMMAND --help` to see the available options. The `add-us`
and `add-find` commands require their identifying and descriptive fields.

## Quick Start: GUI

Run the GUI against the default database from the project root:

```powershell
python -c "from pathlib import Path; from stratigrapher.interface.gui import run_app; raise SystemExit(run_app(Path('stratigrapher.db')))"
```

The GUI initializes the database schema when it opens. The Stratigraphic Units
and Finds tabs have Add, Delete, and Refresh controls. The Harris Matrix tab
generates an image from the records in the database.

## Recording Stratigraphic Units

The CLI requires a positive US/SU number, project identifier, site name,
description, and stratigraphic type:

```text
stratigrapher add-us --us-number 1001 --project-id PROJ-001 --site "Example Site" --description "Cut through earlier deposits" --stratigraphic-type cut
```

Valid types are `layer`, `cut`, `fill`, `wall`, `floor`, `pit`, and `other`.
The GUI's Add action collects the same required information. The Pydantic model
also supports optional composition, color, consistency, dimensions, depth,
elevation, excavation date, excavator, interpretation, and notes.

## Recording Finds

The CLI requires find number, US/SU number, project identifier, material,
category, and description:

```text
stratigrapher add-find --find-number 2 --us-number 1001 --project-id PROJ-001 --material iron --category metal --description "Corroded nail" --chronology "Roman period" --storage-location "Box 4"
```

Valid categories are `ceramic`, `metal`, `glass`, `stone`, `bone`, `organic`,
and `other`. `--measurements`, `--chronology`, `--storage-location`, and
`--notes` are optional. The GUI Add action collects the required fields.

## Generating a Harris Matrix

Generate and save a PNG for a project:

```text
stratigrapher harris --project-id PROJ-001 --output harris_matrix.png
```

The command uses the project's units and persisted stratigraphic relationships.
The GUI can also generate a matrix from its Harris Matrix tab. Relationship
entry is not currently exposed as an add command or GUI form; the matrix uses
relationships already stored in the database.

## Exporting Data

Export units or finds for one project. The output path is required:

```text
stratigrapher export-us-csv --project-id PROJ-001 --output units.csv
stratigrapher export-finds-csv --project-id PROJ-001 --output finds.csv
stratigrapher export-us-excel --project-id PROJ-001 --output units.xlsx
stratigrapher export-finds-excel --project-id PROJ-001 --output finds.xlsx
```

Exports include the database fields, including record IDs. CSV files use UTF-8;
Excel workbooks have a bold header row.

## Troubleshooting

- **`stratigrapher` is not recognized:** activate the project virtual
  environment or reinstall with `pip install -e .`.
- **Missing database tables:** run `stratigrapher init-db` with the same
  `--database` path used by the other command.
- **No records appear:** check the project identifier and database path. List
  commands are scoped by `--project-id`.
- **Harris Matrix generation reports no units:** record units for the selected
  project before generating the matrix.
- **Export or image file cannot be saved:** confirm the output directory exists
  and that you have permission to write there.
- **GUI cannot import PySide6:** install the project dependencies with
  `pip install -e .`.
