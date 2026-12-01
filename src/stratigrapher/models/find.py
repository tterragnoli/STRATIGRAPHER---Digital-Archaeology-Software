"""Pydantic model for an archaeological find."""

from enum import Enum

from pydantic import BaseModel, Field


class FindCategory(str, Enum):
    """Broad material categories used to classify archaeological finds."""

    CERAMIC = "ceramic"
    METAL = "metal"
    GLASS = "glass"
    STONE = "stone"
    BONE = "bone"
    ORGANIC = "organic"
    OTHER = "other"


class Find(BaseModel):
    """Represent a find and its excavation, material, and storage details."""

    find_number: int = Field(gt=0, description="Find number (positive integer)")
    us_number: int = Field(gt=0, description="US/SU number (positive integer)")
    project_id: str = Field(min_length=1, description="Project identifier")
    material: str = Field(min_length=1, description="Find material")
    category: FindCategory = Field(description="Find category")
    description: str = Field(min_length=1, description="Description of the find")
    measurements: str | None = Field(
        default=None, description="Find measurements"
    )
    chronology: str | None = Field(
        default=None, description="Chronological attribution"
    )
    storage_location: str | None = Field(
        default=None, description="Storage location"
    )
    notes: str | None = Field(default=None, description="Additional notes")
