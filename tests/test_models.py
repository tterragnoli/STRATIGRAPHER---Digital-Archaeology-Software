"""Tests for STRATIGRAPHER Pydantic models."""

from datetime import date

import pytest
from pydantic import ValidationError

from stratigrapher.models import (
    Find,
    FindCategory,
    Project,
    RelationshipType,
    Site,
    StratigraphicRelationship,
    StratigraphicType,
    StratigraphicUnit,
)


def test_stratigraphic_unit_valid() -> None:
    unit = StratigraphicUnit(
        us_number=1000,
        project_id="PROJ-001",
        site="Example Site",
        description="Compact brown layer",
        stratigraphic_type=StratigraphicType.LAYER,
    )

    assert unit.us_number == 1000
    assert unit.stratigraphic_type is StratigraphicType.LAYER


@pytest.mark.parametrize(
    "values",
    [
        {
            "us_number": 1000,
            "project_id": "PROJ-001",
            "site": "Example Site",
            "stratigraphic_type": StratigraphicType.LAYER,
        },
        {
            "us_number": -1,
            "project_id": "PROJ-001",
            "site": "Example Site",
            "description": "Invalid unit",
            "stratigraphic_type": StratigraphicType.LAYER,
        },
    ],
)
def test_stratigraphic_unit_invalid(values: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        StratigraphicUnit(**values)


def test_stratigraphic_relationship_valid() -> None:
    relationship = StratigraphicRelationship(
        from_us=1000,
        to_us=1001,
        relationship_type=RelationshipType.COVERS,
    )

    assert relationship.from_us == 1000
    assert relationship.inverse_type is RelationshipType.COVERED_BY


def test_stratigraphic_relationship_rejects_self_relationship() -> None:
    with pytest.raises(ValidationError, match="relationship with itself"):
        StratigraphicRelationship(
            from_us=1000,
            to_us=1000,
            relationship_type=RelationshipType.SAME_AS,
        )


def test_project_valid() -> None:
    project = Project(
        project_id="PROJ-001",
        name="Example Excavation",
        start_date=date(2026, 1, 1),
    )

    assert project.project_id == "PROJ-001"
    assert project.start_date == date(2026, 1, 1)


def test_site_valid() -> None:
    site = Site(
        site_id="SITE-001",
        project_id="PROJ-001",
        name="Example Site",
        latitude=41.9,
        longitude=12.5,
    )

    assert site.site_id == "SITE-001"
    assert site.latitude == 41.9
    assert site.longitude == 12.5


def test_find_valid() -> None:
    find = Find(
        find_number=1,
        us_number=1000,
        project_id="PROJ-001",
        material="clay",
        category=FindCategory.CERAMIC,
        description="Rim sherd",
    )

    assert find.find_number == 1
    assert find.category is FindCategory.CERAMIC
