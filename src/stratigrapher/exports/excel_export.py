"""Excel exports for stratigraphic units and archaeological finds."""

from collections.abc import Sequence
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from stratigrapher.database.models import FindDB, StratigraphicUnitDB


def _write_records(
    records: Sequence[StratigraphicUnitDB | FindDB],
    fieldnames: list[str],
    sheet_name: str,
    output_path: Path,
) -> None:
    """Write model records to an Excel worksheet with a bold header."""
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = sheet_name
    worksheet.append(fieldnames)
    for cell in worksheet[1]:
        cell.font = Font(bold=True)
    for record in records:
        worksheet.append([getattr(record, field) for field in fieldnames])
    workbook.save(output_path)


def export_units_to_excel(
    units: list[StratigraphicUnitDB],
    output_path: Path,
) -> None:
    """Export stratigraphic units and all database fields to Excel."""
    fieldnames = [column.name for column in StratigraphicUnitDB.__table__.columns]
    _write_records(units, fieldnames, "Stratigraphic Units", output_path)


def export_finds_to_excel(finds: list[FindDB], output_path: Path) -> None:
    """Export archaeological finds and all database fields to Excel."""
    fieldnames = [column.name for column in FindDB.__table__.columns]
    _write_records(finds, fieldnames, "Finds", output_path)
