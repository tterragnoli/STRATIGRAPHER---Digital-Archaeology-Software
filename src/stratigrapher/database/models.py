"""SQLAlchemy models for stratigraphic units and relationships."""

from datetime import date

from sqlalchemy import Date, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from stratigrapher.database.base import Base


class StratigraphicUnitDB(Base):
    """Database representation of a stratigraphic unit."""

    __tablename__ = "stratigraphic_units"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    us_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    project_id: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )
    site: Mapped[str] = mapped_column(String(200), nullable=False)
    area: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    stratigraphic_type: Mapped[str] = mapped_column(String(50), nullable=False)
    composition: Mapped[str | None] = mapped_column(String(200), nullable=True)
    color: Mapped[str | None] = mapped_column(String(100), nullable=True)
    consistency: Mapped[str | None] = mapped_column(String(100), nullable=True)
    dimensions: Mapped[str | None] = mapped_column(String(100), nullable=True)
    depth: Mapped[float | None] = mapped_column(Float, nullable=True)
    elevation: Mapped[float | None] = mapped_column(Float, nullable=True)
    excavation_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    excavator: Mapped[str | None] = mapped_column(String(200), nullable=True)
    interpretation: Mapped[str | None] = mapped_column(
        String(1000), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)


class StratigraphicRelationshipDB(Base):
    """Database representation of a relationship between stratigraphic units."""

    __tablename__ = "stratigraphic_relationships"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    from_us: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    to_us: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    relationship_type: Mapped[str] = mapped_column(String(50), nullable=False)
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)


class FindDB(Base):
    """Database representation of an archaeological find."""

    __tablename__ = "finds"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    find_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    us_number: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    project_id: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True
    )
    material: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    measurements: Mapped[str | None] = mapped_column(String(200), nullable=True)
    chronology: Mapped[str | None] = mapped_column(String(200), nullable=True)
    storage_location: Mapped[str | None] = mapped_column(String(200), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)
