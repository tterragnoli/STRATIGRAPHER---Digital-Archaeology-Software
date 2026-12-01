"""Pydantic model for directed relationships between stratigraphic units."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, model_validator


class RelationshipType(str, Enum):
    """Types of stratigraphic relationships between units."""

    COVERS = "covers"
    COVERED_BY = "covered_by"
    CUTS = "cuts"
    CUT_BY = "cut_by"
    FILLS = "fills"
    FILLED_BY = "filled_by"
    ABUTS = "abuts"
    ABUTTED_BY = "abutted_by"
    SAME_AS = "same_as"
    OVERLIES = "overlies"
    UNDERLIES = "underlies"


INVERSE_RELATIONSHIPS: dict[RelationshipType, RelationshipType] = {
    RelationshipType.COVERS: RelationshipType.COVERED_BY,
    RelationshipType.COVERED_BY: RelationshipType.COVERS,
    RelationshipType.CUTS: RelationshipType.CUT_BY,
    RelationshipType.CUT_BY: RelationshipType.CUTS,
    RelationshipType.FILLS: RelationshipType.FILLED_BY,
    RelationshipType.FILLED_BY: RelationshipType.FILLS,
    RelationshipType.ABUTS: RelationshipType.ABUTTED_BY,
    RelationshipType.ABUTTED_BY: RelationshipType.ABUTS,
    RelationshipType.SAME_AS: RelationshipType.SAME_AS,
    RelationshipType.OVERLIES: RelationshipType.UNDERLIES,
    RelationshipType.UNDERLIES: RelationshipType.OVERLIES,
}


class StratigraphicRelationship(BaseModel):
    """A one-direction relationship with its inverse available via ``inverse_type``."""

    from_us: int = Field(gt=0, description="US/SU number of the source unit")
    to_us: int = Field(gt=0, description="US/SU number of the target unit")
    relationship_type: RelationshipType = Field(
        description="Type of relationship"
    )
    notes: str | None = Field(default=None, description="Additional notes")

    @model_validator(mode="after")
    def check_not_self_relationship(self) -> StratigraphicRelationship:
        if self.from_us == self.to_us:
            raise ValueError("A unit cannot have a relationship with itself")
        return self

    @property
    def inverse_type(self) -> RelationshipType:
        """Return the inverse relationship type."""
        return INVERSE_RELATIONSHIPS[self.relationship_type]
