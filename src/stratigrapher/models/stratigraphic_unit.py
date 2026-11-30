"""Pydantic model for recording archaeological stratigraphic units."""

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


class StratigraphicType(str, Enum):
    """Categories used to classify a stratigraphic unit."""

    LAYER = "layer"
    CUT = "cut"
    FILL = "fill"
    WALL = "wall"
    FLOOR = "floor"
    PIT = "pit"
    OTHER = "other"


class StratigraphicUnit(BaseModel):
    """A recorded US/SU and its archaeological description and context."""

    # --- Identification ---
    us_number: int = Field(gt=0, description="US/SU number (positive integer)")
    project_id: str = Field(min_length=1, description="Project identifier")
    site: str = Field(min_length=1, description="Site name")
    area: str | None = Field(default=None, description="Area, sector, or trench")

    # --- Description ---
    description: str = Field(
        min_length=1, description="Description of the unit"
    )
    stratigraphic_type: StratigraphicType = Field(
        description="Type of stratigraphic unit"
    )
    composition: str | None = Field(
        default=None, description="Composition (e.g., sandy, clayey)"
    )
    color: str | None = Field(
        default=None, description="Color (e.g., brown, dark brown)"
    )
    consistency: str | None = Field(
        default=None, description="Consistency (e.g., compact, loose)"
    )
    dimensions: str | None = Field(
        default=None, description="Dimensions (e.g., 2m x 1.5m)"
    )

    # --- Measurements ---
    depth: float | None = Field(
        default=None, ge=0, description="Depth in meters"
    )
    elevation: float | None = Field(
        default=None, description="Elevation in meters above sea level"
    )

    # --- Excavation ---
    excavation_date: date | None = Field(
        default=None, description="Date of excavation"
    )
    excavator: str | None = Field(default=None, description="Name of the excavator")

    # --- Interpretation ---
    interpretation: str | None = Field(
        default=None, description="Archaeological interpretation"
    )
    notes: str | None = Field(default=None, description="Additional notes")
