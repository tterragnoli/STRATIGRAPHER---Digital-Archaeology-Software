"""Repository operations for persisted stratigraphic units."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from stratigrapher.database.models import StratigraphicUnitDB
from stratigrapher.models import StratigraphicUnit


class StratigraphicUnitRepository:
    """Create, retrieve, list, and delete stratigraphic units."""

    def __init__(self, session: Session) -> None:
        """Store the database session used by repository operations."""
        self._session = session

    def add(self, unit: StratigraphicUnit) -> StratigraphicUnitDB:
        """Persist a Pydantic stratigraphic unit and return its database row."""
        values = unit.model_dump()
        values["stratigraphic_type"] = unit.stratigraphic_type.value
        db_unit = StratigraphicUnitDB(**values)
        self._session.add(db_unit)
        self._session.commit()
        self._session.refresh(db_unit)
        return db_unit

    def get(
        self,
        us_number: int,
        project_id: str,
    ) -> StratigraphicUnitDB | None:
        """Find a unit by its US/SU number and project identifier."""
        statement = select(StratigraphicUnitDB).where(
            StratigraphicUnitDB.us_number == us_number,
            StratigraphicUnitDB.project_id == project_id,
        )
        return self._session.execute(statement).scalar_one_or_none()

    def list_all(self, project_id: str) -> list[StratigraphicUnitDB]:
        """List a project's units ordered by US/SU number."""
        statement = (
            select(StratigraphicUnitDB)
            .where(StratigraphicUnitDB.project_id == project_id)
            .order_by(StratigraphicUnitDB.us_number)
        )
        return list(self._session.execute(statement).scalars().all())

    def delete(self, us_number: int, project_id: str) -> bool:
        """Delete a project unit, returning whether a row was found."""
        db_unit = self.get(us_number, project_id)
        if db_unit is None:
            return False
        self._session.delete(db_unit)
        self._session.commit()
        return True
