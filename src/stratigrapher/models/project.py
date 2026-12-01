"""Pydantic model for an archaeological project."""

from datetime import date

from pydantic import BaseModel, Field


class Project(BaseModel):
    """Represent an archaeological project and its administrative details."""

    project_id: str = Field(
        min_length=1, description="Unique project identifier"
    )
    name: str = Field(min_length=1, description="Project name")
    description: str | None = Field(default=None, description="Project description")
    director: str | None = Field(default=None, description="Project director")
    institution: str | None = Field(
        default=None, description="Associated institution"
    )
    country: str | None = Field(
        default=None, description="Country where the project is located"
    )
    start_date: date | None = Field(default=None, description="Project start date")
    end_date: date | None = Field(default=None, description="Project end date")
    notes: str | None = Field(default=None, description="Additional project notes")
