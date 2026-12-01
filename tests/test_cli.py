"""Tests for STRATIGRAPHER command-line commands."""

from pathlib import Path

import pytest

from stratigrapher.interface.cli import main


def _run_cli(
    database_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: str,
    *arguments: str,
) -> tuple[int, str, str]:
    result = main(
        [command, "--database", str(database_path), *arguments]
    )
    captured = capsys.readouterr()
    return result, captured.out, captured.err


def test_commands_print_expected_messages_and_return_success(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    database_path = tmp_path / "stratigrapher.db"

    result, output, error = _run_cli(database_path, capsys, "init-db")
    assert result == 0
    assert output == f"Database initialized: {database_path}\n"
    assert error == ""

    result, output, error = _run_cli(
        database_path,
        capsys,
        "add-us",
        "--us-number",
        "101",
        "--project-id",
        "PROJ-001",
        "--site",
        "Trench A",
        "--description",
        "Layer deposit",
        "--stratigraphic-type",
        "layer",
    )
    assert result == 0
    assert output == "Added US 101 to project PROJ-001.\n"
    assert error == ""

    result, output, error = _run_cli(
        database_path,
        capsys,
        "add-find",
        "--find-number",
        "1",
        "--us-number",
        "101",
        "--project-id",
        "PROJ-001",
        "--material",
        "ceramic",
        "--category",
        "ceramic",
        "--description",
        "Pottery sherd",
    )
    assert result == 0
    assert output == "Added find 1 from US 101 to project PROJ-001.\n"
    assert error == ""

    result, output, error = _run_cli(
        database_path, capsys, "list-us", "--project-id", "PROJ-001"
    )
    assert result == 0
    assert output == (
        "US 101 | PROJ-001 | Trench A | layer | Layer deposit\n"
    )
    assert error == ""

    result, output, error = _run_cli(
        database_path, capsys, "list-finds", "--project-id", "PROJ-001"
    )
    assert result == 0
    assert output == "Find 1 | US 101 | ceramic | ceramic | Pottery sherd\n"
    assert error == ""

    result, output, error = _run_cli(
        database_path,
        capsys,
        "list-finds-by-us",
        "--us-number",
        "101",
        "--project-id",
        "PROJ-001",
    )
    assert result == 0
    assert output == "Find 1 | US 101 | ceramic | ceramic | Pottery sherd\n"
    assert error == ""

    matrix_path = tmp_path / "matrix.png"
    result, output, error = _run_cli(
        database_path,
        capsys,
        "harris",
        "--project-id",
        "PROJ-001",
        "--output",
        str(matrix_path),
    )
    assert result == 0
    assert output == f"Harris Matrix saved to {matrix_path}\n"
    assert error == ""
    assert matrix_path.is_file()

    unit_csv_path = tmp_path / "units.csv"
    result, output, error = _run_cli(
        database_path,
        capsys,
        "export-us-csv",
        "--project-id",
        "PROJ-001",
        "--output",
        str(unit_csv_path),
    )
    assert result == 0
    assert output == f"Exported 1 units to {unit_csv_path}\n"
    assert error == ""
    assert unit_csv_path.is_file()

    finds_csv_path = tmp_path / "finds.csv"
    result, output, error = _run_cli(
        database_path,
        capsys,
        "export-finds-csv",
        "--project-id",
        "PROJ-001",
        "--output",
        str(finds_csv_path),
    )
    assert result == 0
    assert output == f"Exported 1 finds to {finds_csv_path}\n"
    assert error == ""
    assert finds_csv_path.is_file()

    unit_excel_path = tmp_path / "units.xlsx"
    result, output, error = _run_cli(
        database_path,
        capsys,
        "export-us-excel",
        "--project-id",
        "PROJ-001",
        "--output",
        str(unit_excel_path),
    )
    assert result == 0
    assert output == f"Exported 1 units to {unit_excel_path}\n"
    assert error == ""
    assert unit_excel_path.is_file()

    finds_excel_path = tmp_path / "finds.xlsx"
    result, output, error = _run_cli(
        database_path,
        capsys,
        "export-finds-excel",
        "--project-id",
        "PROJ-001",
        "--output",
        str(finds_excel_path),
    )
    assert result == 0
    assert output == f"Exported 1 finds to {finds_excel_path}\n"
    assert error == ""
    assert finds_excel_path.is_file()


def test_invalid_unit_number_returns_validation_exit_code(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    database_path = tmp_path / "stratigrapher.db"
    assert _run_cli(database_path, capsys, "init-db")[0] == 0

    result, output, error = _run_cli(
        database_path,
        capsys,
        "add-us",
        "--us-number",
        "0",
        "--project-id",
        "PROJ-001",
        "--site",
        "Trench A",
        "--description",
        "Layer deposit",
        "--stratigraphic-type",
        "layer",
    )

    assert result == 2
    assert output == ""
    assert "us_number:" in error
