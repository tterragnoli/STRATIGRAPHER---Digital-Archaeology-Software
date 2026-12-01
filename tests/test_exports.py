"""Tests for CSV and Excel exports."""

import csv

import pytest
from openpyxl import load_workbook

from stratigrapher.database import (
    FindRepository,
    StratigraphicUnitRepository,
    create_db_engine,
    create_session_factory,
    init_db,
)
from stratigrapher.database.models import FindDB, StratigraphicUnitDB
from stratigrapher.exports import (
    export_finds_to_csv,
    export_finds_to_excel,
    export_units_to_csv,
    export_units_to_excel,
)
from stratigrapher.models import (
    Find,
    FindCategory,
    StratigraphicType,
    StratigraphicUnit,
)


@pytest.fixture
def export_records(tmp_path) -> tuple[list[StratigraphicUnitDB], list[FindDB]]:
    engine = create_db_engine(tmp_path / "exports.db")
    init_db(engine)
    try:
        session_factory = create_session_factory(engine)
        with session_factory() as session:
            units = [
                StratigraphicUnitRepository(session).add(
                    StratigraphicUnit(
                        us_number=1000,
                        project_id="PROJ-001",
                        site="Example Site",
                        description="Layer",
                        stratigraphic_type=StratigraphicType.LAYER,
                    )
                )
            ]
            finds = [
                FindRepository(session).add(
                    Find(
                        find_number=1,
                        us_number=1000,
                        project_id="PROJ-001",
                        material="clay",
                        category=FindCategory.CERAMIC,
                        description="Rim sherd",
                    )
                )
            ]
        yield units, finds
    finally:
        engine.dispose()


def test_export_units_to_csv_creates_file_with_headers(
    tmp_path,
    export_records: tuple[list[StratigraphicUnitDB], list[FindDB]],
) -> None:
    units, _ = export_records
    output_path = tmp_path / "units.csv"

    export_units_to_csv(units, output_path)

    with output_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        assert reader.fieldnames == [
            column.name for column in StratigraphicUnitDB.__table__.columns
        ]
        assert next(reader)["us_number"] == "1000"


def test_export_finds_to_csv_creates_file_with_headers(
    tmp_path,
    export_records: tuple[list[StratigraphicUnitDB], list[FindDB]],
) -> None:
    _, finds = export_records
    output_path = tmp_path / "finds.csv"

    export_finds_to_csv(finds, output_path)

    with output_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        assert reader.fieldnames == [
            column.name for column in FindDB.__table__.columns
        ]
        assert next(reader)["description"] == "Rim sherd"


def test_export_units_to_excel_creates_file_with_bold_headers(
    tmp_path,
    export_records: tuple[list[StratigraphicUnitDB], list[FindDB]],
) -> None:
    units, _ = export_records
    output_path = tmp_path / "units.xlsx"

    export_units_to_excel(units, output_path)

    assert output_path.is_file()
    workbook = load_workbook(output_path)
    worksheet = workbook["Stratigraphic Units"]
    assert [cell.value for cell in worksheet[1]] == [
        column.name for column in StratigraphicUnitDB.__table__.columns
    ]
    assert all(cell.font.bold for cell in worksheet[1])
    workbook.close()


def test_export_finds_to_excel_creates_file_with_bold_headers(
    tmp_path,
    export_records: tuple[list[StratigraphicUnitDB], list[FindDB]],
) -> None:
    _, finds = export_records
    output_path = tmp_path / "finds.xlsx"

    export_finds_to_excel(finds, output_path)

    assert output_path.is_file()
    workbook = load_workbook(output_path)
    worksheet = workbook["Finds"]
    assert [cell.value for cell in worksheet[1]] == [
        column.name for column in FindDB.__table__.columns
    ]
    assert all(cell.font.bold for cell in worksheet[1])
    workbook.close()
