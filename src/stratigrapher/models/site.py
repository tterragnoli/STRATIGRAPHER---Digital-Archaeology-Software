"""Pydantic model for an archaeological site."""

from pydantic import BaseModel, Field


class Site(BaseModel):
    """Represent a site associated with an archaeological project."""

    site_id: str = Field(min_length=1, description="Unique site identifier")
    project_id: str = Field(min_length=1, description="Project identifier")
    name: str = Field(min_length=1, description="Site name")
    description: str | None = Field(default=None, description="Site description")
    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90,
        description="Latitude in decimal degrees",
    )
    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180,
        description="Longitude in decimal degrees",
    )
    elevation: float | None = Field(
        default=None, description="Elevation in meters"
    )
    notes: str | None = Field(default=None, description="Additional site notes")
