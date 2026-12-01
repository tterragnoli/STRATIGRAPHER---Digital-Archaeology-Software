"""Command-line tools for STRATIGRAPHER."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from stratigrapher.database import (
    FindDB,
    FindRepository,
    StratigraphicUnitDB,
    StratigraphicUnitRepository,
    create_db_engine,
    create_session_factory,
    init_db,
)
from stratigrapher.database.models import StratigraphicRelationshipDB
from stratigrapher.exports import (
    export_finds_to_csv,
    export_finds_to_excel,
    export_units_to_csv,
    export_units_to_excel,
)
from stratigrapher.models import (
    Find,
    FindCategory,
    RelationshipType,
    StratigraphicRelationship,
    StratigraphicType,
    StratigraphicUnit,
)
from stratigrapher.stratigraphy import HarrisMatrix, StratigraphicGraph


@contextmanager
def _open_database(
    database_path: Path,
) -> Iterator[tuple[Engine, sessionmaker[Session]]]:
    """Open a database engine and dispose it after the operation."""
    engine = create_db_engine(database_path)
    try:
        yield engine, create_session_factory(engine)
    finally:
        engine.dispose()


def _build_parser() -> argparse.ArgumentParser:
    """Create the argument parser and its subcommands."""
    parser = argparse.ArgumentParser(
        prog="stratigrapher",
        description="Manage archaeological stratigraphic units and matrices.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    database_arguments = argparse.ArgumentParser(add_help=False)
    database_arguments.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )

    project_arguments = argparse.ArgumentParser(add_help=False)
    project_arguments.add_argument("--project-id", required=True)

    commands.add_parser(
        "init-db",
        help="initialize the database",
        parents=[database_arguments],
    )

    add_parser = commands.add_parser(
        "add-us",
        help="add a stratigraphic unit",
        parents=[database_arguments, project_arguments],
    )
    add_parser.add_argument("--us-number", type=int, required=True)
    add_parser.add_argument("--site", required=True)
    add_parser.add_argument("--description", required=True)
    add_parser.add_argument(
        "--stratigraphic-type",
        choices=[item.value for item in StratigraphicType],
        required=True,
    )

    find_parser = commands.add_parser(
        "add-find",
        help="add an archaeological find",
        parents=[database_arguments, project_arguments],
    )
    find_parser.add_argument("--find-number", type=int, required=True)
    find_parser.add_argument("--us-number", type=int, required=True)
    find_parser.add_argument("--material", required=True)
    find_parser.add_argument(
        "--category",
        choices=[item.value for item in FindCategory],
        required=True,
    )
    find_parser.add_argument("--description", required=True)
    find_parser.add_argument("--measurements")
    find_parser.add_argument("--chronology")
    find_parser.add_argument("--storage-location")
    find_parser.add_argument("--notes")

    commands.add_parser(
        "list-us",
        help="list stratigraphic units",
        parents=[database_arguments, project_arguments],
    )

    commands.add_parser(
        "list-finds",
        help="list a project's archaeological finds",
        parents=[database_arguments, project_arguments],
    )

    list_finds_by_us_parser = commands.add_parser(
        "list-finds-by-us",
        help="list finds from a stratigraphic unit",
        parents=[database_arguments, project_arguments],
    )
    list_finds_by_us_parser.add_argument("--us-number", type=int, required=True)

    export_commands = (
        ("export-us-csv", "export project US records to CSV"),
        ("export-finds-csv", "export project finds to CSV"),
        ("export-us-excel", "export project US records to Excel"),
        ("export-finds-excel", "export project finds to Excel"),
    )
    for command, help_text in export_commands:
        export_parser = commands.add_parser(
            command,
            help=help_text,
            parents=[database_arguments, project_arguments],
        )
        export_parser.add_argument("--output", type=Path, required=True)

    harris_parser = commands.add_parser(
        "harris",
        help="generate a Harris Matrix PNG",
        parents=[database_arguments, project_arguments],
    )
    harris_parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="output PNG path",
    )
    return parser


def _init_database(database_path: Path) -> int:
    """Initialize the database schema."""
    try:
        with _open_database(database_path) as (engine, _):
            init_db(engine)
    except SQLAlchemyError as error:
        print(f"Could not initialize database: {error}", file=sys.stderr)
        return 1
    print(f"Database initialized: {database_path}")
    return 0


def _add_unit(
    database_path: Path,
    us_number: int,
    project_id: str,
    site: str,
    description: str,
    stratigraphic_type: str,
) -> int:
    """Create and save a stratigraphic unit from command-line arguments."""
    try:
        unit = StratigraphicUnit(
            us_number=us_number,
            project_id=project_id,
            site=site,
            description=description,
            stratigraphic_type=StratigraphicType(stratigraphic_type),
        )
    except ValidationError as error:
        for detail in error.errors():
            field = ".".join(str(part) for part in detail["loc"])
            print(f"{field}: {detail['msg']}", file=sys.stderr)
        return 2

    try:
        with (
            _open_database(database_path) as (_, session_factory),
            session_factory() as session,
        ):
            saved_unit = StratigraphicUnitRepository(session).add(unit)
    except SQLAlchemyError as error:
        print(f"Could not save stratigraphic unit: {error}", file=sys.stderr)
        return 1

    print(f"Added US {saved_unit.us_number} to project {saved_unit.project_id}.")
    return 0


def _add_find(
    database_path: Path,
    find_number: int,
    us_number: int,
    project_id: str,
    material: str,
    category: str,
    description: str,
    measurements: str | None,
    chronology: str | None,
    storage_location: str | None,
    notes: str | None,
) -> int:
    """Create and save an archaeological find from command-line arguments."""
    try:
        find = Find(
            find_number=find_number,
            us_number=us_number,
            project_id=project_id,
            material=material,
            category=FindCategory(category),
            description=description,
            measurements=measurements,
            chronology=chronology,
            storage_location=storage_location,
            notes=notes,
        )
    except ValidationError as error:
        for detail in error.errors():
            field = ".".join(str(part) for part in detail["loc"])
            print(f"{field}: {detail['msg']}", file=sys.stderr)
        return 2

    try:
        with (
            _open_database(database_path) as (_, session_factory),
            session_factory() as session,
        ):
            saved_find = FindRepository(session).add(find)
    except SQLAlchemyError as error:
        print(f"Could not save find: {error}", file=sys.stderr)
        return 1

    print(
        f"Added find {saved_find.find_number} from US {saved_find.us_number} "
        f"to project {saved_find.project_id}."
    )
    return 0


def _list_finds(
    database_path: Path,
    project_id: str,
    us_number: int | None = None,
) -> int:
    """Print project finds, optionally filtered by stratigraphic unit."""
    try:
        with (
            _open_database(database_path) as (_, session_factory),
            session_factory() as session,
        ):
            repository = FindRepository(session)
            finds = (
                repository.list_all(project_id)
                if us_number is None
                else repository.list_by_us(us_number, project_id)
            )
    except SQLAlchemyError as error:
        print(f"Could not list finds: {error}", file=sys.stderr)
        return 1

    if not finds:
        print("No finds found.")
        return 0

    for find in finds:
        print(
            f"Find {find.find_number} | US {find.us_number} | {find.material} | "
            f"{find.category} | {find.description}"
        )
    return 0


def _list_units(database_path: Path, project_id: str) -> int:
    """Print all stratigraphic units for a project."""
    try:
        with (
            _open_database(database_path) as (_, session_factory),
            session_factory() as session,
        ):
            units = StratigraphicUnitRepository(session).list_all(project_id)
    except SQLAlchemyError as error:
        print(f"Could not list stratigraphic units: {error}", file=sys.stderr)
        return 1

    if not units:
        print("No stratigraphic units found.")
        return 0

    for unit in units:
        print(
            f"US {unit.us_number} | {unit.project_id} | {unit.site} | "
            f"{unit.stratigraphic_type} | {unit.description}"
        )
    return 0


def _export_units(
    database_path: Path,
    project_id: str,
    output_path: Path,
    exporter: Callable[[list[StratigraphicUnitDB], Path], None],
) -> int:
    """Export a project's stratigraphic units."""
    try:
        with (
            _open_database(database_path) as (_, session_factory),
            session_factory() as session,
        ):
            units = StratigraphicUnitRepository(session).list_all(project_id)
        exporter(units, output_path)
    except SQLAlchemyError as error:
        print(f"Could not load units for export: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Could not write unit export: {error}", file=sys.stderr)
        return 1

    print(f"Exported {len(units)} units to {output_path}")
    return 0


def _export_finds(
    database_path: Path,
    project_id: str,
    output_path: Path,
    exporter: Callable[[list[FindDB], Path], None],
) -> int:
    """Export a project's archaeological finds."""
    try:
        with (
            _open_database(database_path) as (_, session_factory),
            session_factory() as session,
        ):
            finds = FindRepository(session).list_all(project_id)
        exporter(finds, output_path)
    except SQLAlchemyError as error:
        print(f"Could not load finds for export: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Could not write find export: {error}", file=sys.stderr)
        return 1

    print(f"Exported {len(finds)} finds to {output_path}")
    return 0


def _generate_harris_matrix(
    database_path: Path,
    project_id: str,
    output_path: Path,
) -> int:
    """Load a project's units and relationships, then save a matrix image."""
    try:
        with (
            _open_database(database_path) as (_, session_factory),
            session_factory() as session,
        ):
            units = StratigraphicUnitRepository(session).list_all(project_id)
            relationships = list(
                session.scalars(select(StratigraphicRelationshipDB)).all()
            )
    except SQLAlchemyError as error:
        print(f"Could not load stratigraphic data: {error}", file=sys.stderr)
        return 1

    graph = StratigraphicGraph()
    for unit in units:
        graph.add_unit(unit.us_number)
    unit_numbers = {unit.us_number for unit in units}
    try:
        for relationship in relationships:
            if (
                relationship.from_us not in unit_numbers
                or relationship.to_us not in unit_numbers
            ):
                continue
            graph.add_relationship(
                StratigraphicRelationship(
                    from_us=relationship.from_us,
                    to_us=relationship.to_us,
                    relationship_type=RelationshipType(
                        relationship.relationship_type
                    ),
                    notes=relationship.notes,
                )
            )
    except (ValueError, ValidationError) as error:
        print(f"Invalid stored stratigraphic relationship: {error}", file=sys.stderr)
        return 1

    if graph.unit_count() == 0:
        print("Cannot generate a Harris Matrix: no stratigraphic units found.")
        return 1

    try:
        HarrisMatrix(graph).draw(output_path)
    except OSError as error:
        print(f"Could not save Harris Matrix: {error}", file=sys.stderr)
        return 1
    print(f"Harris Matrix saved to {output_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the STRATIGRAPHER command-line interface."""
    args = _build_parser().parse_args(argv)
    handlers: dict[str, Callable[[argparse.Namespace], int]] = {
        "init-db": lambda options: _init_database(options.database),
        "add-us": lambda options: _add_unit(
            options.database,
            options.us_number,
            options.project_id,
            options.site,
            options.description,
            options.stratigraphic_type,
        ),
        "add-find": lambda options: _add_find(
            options.database,
            options.find_number,
            options.us_number,
            options.project_id,
            options.material,
            options.category,
            options.description,
            options.measurements,
            options.chronology,
            options.storage_location,
            options.notes,
        ),
        "list-finds": lambda options: _list_finds(
            options.database,
            options.project_id,
        ),
        "list-finds-by-us": lambda options: _list_finds(
            options.database,
            options.project_id,
            options.us_number,
        ),
        "export-us-csv": lambda options: _export_units(
            options.database,
            options.project_id,
            options.output,
            export_units_to_csv,
        ),
        "export-finds-csv": lambda options: _export_finds(
            options.database,
            options.project_id,
            options.output,
            export_finds_to_csv,
        ),
        "export-us-excel": lambda options: _export_units(
            options.database,
            options.project_id,
            options.output,
            export_units_to_excel,
        ),
        "export-finds-excel": lambda options: _export_finds(
            options.database,
            options.project_id,
            options.output,
            export_finds_to_excel,
        ),
        "list-us": lambda options: _list_units(
            options.database,
            options.project_id,
        ),
        "harris": lambda options: _generate_harris_matrix(
            options.database,
            options.project_id,
            options.output,
        ),
    }
    handler = handlers.get(args.command)
    if handler is None:
        return 2
    return handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
