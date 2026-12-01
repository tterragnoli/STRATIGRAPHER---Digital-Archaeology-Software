"""Command-line tools for STRATIGRAPHER."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from stratigrapher.database import (
    FindRepository,
    StratigraphicUnitRepository,
    create_db_engine,
    create_session_factory,
    init_db,
)
from stratigrapher.database.models import StratigraphicRelationshipDB
from stratigrapher.models import (
    Find,
    FindCategory,
    RelationshipType,
    StratigraphicRelationship,
    StratigraphicType,
    StratigraphicUnit,
)
from stratigrapher.stratigraphy import HarrisMatrix, StratigraphicGraph


def _build_parser() -> argparse.ArgumentParser:
    """Create the argument parser and its subcommands."""
    parser = argparse.ArgumentParser(
        prog="stratigrapher",
        description="Manage archaeological stratigraphic units and matrices.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    init_parser = commands.add_parser("init-db", help="initialize the database")
    init_parser.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )

    add_parser = commands.add_parser("add-us", help="add a stratigraphic unit")
    add_parser.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )
    add_parser.add_argument("--us-number", type=int, required=True)
    add_parser.add_argument("--project-id", required=True)
    add_parser.add_argument("--site", required=True)
    add_parser.add_argument("--description", required=True)
    add_parser.add_argument(
        "--stratigraphic-type",
        choices=[item.value for item in StratigraphicType],
        required=True,
    )

    find_parser = commands.add_parser("add-find", help="add an archaeological find")
    find_parser.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )
    find_parser.add_argument("--find-number", type=int, required=True)
    find_parser.add_argument("--us-number", type=int, required=True)
    find_parser.add_argument("--project-id", required=True)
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

    list_parser = commands.add_parser("list-us", help="list stratigraphic units")
    list_parser.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )
    list_parser.add_argument("--project-id", required=True)

    list_finds_parser = commands.add_parser(
        "list-finds", help="list a project's archaeological finds"
    )
    list_finds_parser.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )
    list_finds_parser.add_argument("--project-id", required=True)

    list_finds_by_us_parser = commands.add_parser(
        "list-finds-by-us", help="list finds from a stratigraphic unit"
    )
    list_finds_by_us_parser.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )
    list_finds_by_us_parser.add_argument("--us-number", type=int, required=True)
    list_finds_by_us_parser.add_argument("--project-id", required=True)

    harris_parser = commands.add_parser(
        "harris", help="generate a Harris Matrix PNG"
    )
    harris_parser.add_argument(
        "--database",
        type=Path,
        default=Path("stratigrapher.db"),
        help="database file path (default: stratigrapher.db)",
    )
    harris_parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="output PNG path",
    )
    harris_parser.add_argument("--project-id", required=True)
    return parser


def _init_database(database_path: Path) -> int:
    """Initialize the database schema."""
    engine = create_db_engine(database_path)
    try:
        init_db(engine)
    except SQLAlchemyError as error:
        print(f"Could not initialize database: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()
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

    engine = create_db_engine(database_path)
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            saved_unit = StratigraphicUnitRepository(session).add(unit)
    except SQLAlchemyError as error:
        print(f"Could not save stratigraphic unit: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()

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

    engine = create_db_engine(database_path)
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            saved_find = FindRepository(session).add(find)
    except SQLAlchemyError as error:
        print(f"Could not save find: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()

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
    engine = create_db_engine(database_path)
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            repository = FindRepository(session)
            finds = (
                repository.list_all(project_id)
                if us_number is None
                else repository.list_by_us(us_number, project_id)
            )
    except SQLAlchemyError as error:
        print(f"Could not list finds: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()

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
    engine = create_db_engine(database_path)
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            units = StratigraphicUnitRepository(session).list_all(project_id)
    except SQLAlchemyError as error:
        print(f"Could not list stratigraphic units: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()

    if not units:
        print("No stratigraphic units found.")
        return 0

    for unit in units:
        print(
            f"US {unit.us_number} | {unit.project_id} | {unit.site} | "
            f"{unit.stratigraphic_type} | {unit.description}"
        )
    return 0


def _generate_harris_matrix(
    database_path: Path,
    project_id: str,
    output_path: Path,
) -> int:
    """Load a project's units and relationships, then save a matrix image."""
    engine = create_db_engine(database_path)
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            units = StratigraphicUnitRepository(session).list_all(project_id)
            relationships = list(
                session.scalars(select(StratigraphicRelationshipDB)).all()
            )
    except SQLAlchemyError as error:
        print(f"Could not load stratigraphic data: {error}", file=sys.stderr)
        return 1
    finally:
        engine.dispose()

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
    if args.command == "init-db":
        return _init_database(args.database)
    if args.command == "add-us":
        return _add_unit(
            args.database,
            args.us_number,
            args.project_id,
            args.site,
            args.description,
            args.stratigraphic_type,
        )
    if args.command == "add-find":
        return _add_find(
            args.database,
            args.find_number,
            args.us_number,
            args.project_id,
            args.material,
            args.category,
            args.description,
            args.measurements,
            args.chronology,
            args.storage_location,
            args.notes,
        )
    if args.command == "list-finds":
        return _list_finds(args.database, args.project_id)
    if args.command == "list-finds-by-us":
        return _list_finds(
            args.database,
            args.project_id,
            args.us_number,
        )
    if args.command == "list-us":
        return _list_units(args.database, args.project_id)
    if args.command == "harris":
        return _generate_harris_matrix(
            args.database,
            args.project_id,
            args.output,
        )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
