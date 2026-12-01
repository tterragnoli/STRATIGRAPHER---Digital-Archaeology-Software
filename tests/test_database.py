"""Tests for SQLite schema and repository operations."""

from datetime import date

import pytest
from sqlalchemy import inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from stratigrapher.database import (
    FindRepository,
    StratigraphicUnitRepository,
    create_db_engine,
    create_session_factory,
    init_db,
)
from stratigrapher.models import (
    Find,
    FindCategory,
    StratigraphicType,
    StratigraphicUnit,
)


@pytest.fixture
def engine(tmp_path) -> Engine:
    database_engine = create_db_engine(tmp_path / "test.db")
    init_db(database_engine)
    yield database_engine
    database_engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Session:
    session_factory = create_session_factory(engine)
    with session_factory() as database_session:
        yield database_session


def test_init_db_creates_tables(tmp_path) -> None:
    engine = create_db_engine(tmp_path / "schema.db")
    try:
        init_db(engine)
        tables = set(inspect(engine).get_table_names())
        assert {
            "stratigraphic_units",
            "stratigraphic_relationships",
            "finds",
        } <= tables
    finally:
        engine.dispose()


def test_stratigraphic_unit_repository(session: Session) -> None:
    repository = StratigraphicUnitRepository(session)
    added = repository.add(
        StratigraphicUnit(
            us_number=1000,
            project_id="PROJ-001",
            site="Example Site",
            description="Layer",
            stratigraphic_type=StratigraphicType.LAYER,
            excavation_date=date(2026, 1, 1),
        )
    )
    repository.add(
        StratigraphicUnit(
            us_number=1001,
            project_id="PROJ-001",
            site="Example Site",
            description="Fill",
            stratigraphic_type=StratigraphicType.FILL,
        )
    )

    assert added.id is not None
    assert added.stratigraphic_type == "layer"
    assert repository.get(1000, "PROJ-001").id == added.id
    assert [unit.us_number for unit in repository.list_all("PROJ-001")] == [
        1000,
        1001,
    ]
    assert repository.delete(1000, "PROJ-001") is True
    assert repository.get(1000, "PROJ-001") is None
    assert repository.delete(9999, "PROJ-001") is False


def test_find_repository(session: Session) -> None:
    repository = FindRepository(session)
    added = repository.add(
        Find(
            find_number=1,
            us_number=1000,
            project_id="PROJ-001",
            material="clay",
            category=FindCategory.CERAMIC,
            description="Rim sherd",
        )
    )
    repository.add(
        Find(
            find_number=2,
            us_number=1001,
            project_id="PROJ-001",
            material="iron",
            category=FindCategory.METAL,
            description="Nail",
        )
    )
    repository.add(
        Find(
            find_number=3,
            us_number=1000,
            project_id="PROJ-002",
            material="glass",
            category=FindCategory.GLASS,
            description="Glass fragment",
        )
    )

    assert added.category == "ceramic"
    assert repository.get(1, "PROJ-001").id == added.id
    assert [find.find_number for find in repository.list_all("PROJ-001")] == [
        1,
        2,
    ]
    assert [
        find.find_number for find in repository.list_by_us(1000, "PROJ-001")
    ] == [1]
    assert [
        find.find_number for find in repository.list_by_us(1000, "PROJ-002")
    ] == [3]
    assert repository.delete(1, "PROJ-001") is True
    assert repository.get(1, "PROJ-001") is None
    assert repository.delete(9999, "PROJ-001") is False
