"""CSV exports for stratigraphic units and archaeological finds."""

import csv
from collections.abc import Sequence
from pathlib import Path

from stratigrapher.database.models import FindDB, StratigraphicUnitDB


def _write_records(
    records: Sequence[StratigraphicUnitDB | FindDB],
    fieldnames: list[str],
    output_path: Path,
) -> None:
    """Write model records to a UTF-8 CSV file."""
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(
                {field: getattr(record, field) for field in fieldnames}
            )


def export_units_to_csv(
    units: list[StratigraphicUnitDB],
    output_path: Path,
) -> None:
    """Export stratigraphic units and all database fields to CSV."""
    fieldnames = [column.name for column in StratigraphicUnitDB.__table__.columns]
    _write_records(units, fieldnames, output_path)


def export_finds_to_csv(finds: list[FindDB], output_path: Path) -> None:
    """Export archaeological finds and all database fields to CSV."""
    fieldnames = [column.name for column in FindDB.__table__.columns]
    _write_records(finds, fieldnames, output_path)
