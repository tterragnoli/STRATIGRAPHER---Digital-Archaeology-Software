"""Example: using the database layer."""

from pathlib import Path
from tempfile import TemporaryDirectory

from stratigrapher.database import (
    StratigraphicUnitRepository,
    create_db_engine,
    create_session_factory,
    init_db,
)
from stratigrapher.models import StratigraphicType, StratigraphicUnit


def main() -> None:
    """Demonstrate the database layer."""
    print("=" * 60)
    print("STRATIGRAPHER — Database demo")
    print("=" * 60)

    with TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        print(f"\nDatabase: {db_path}")

        engine = create_db_engine(db_path)
        init_db(engine)
        print("Tables created.")

        SessionFactory = create_session_factory(engine)
        with SessionFactory() as session:
            repo = StratigraphicUnitRepository(session)

            print("\n1. Adding a unit...")
            unit = StratigraphicUnit(
                us_number=1000,
                project_id="PROJ-001",
                site="Example Site",
                description="Compact brown layer",
                stratigraphic_type=StratigraphicType.LAYER,
            )
            db_unit = repo.add(unit)
            print(f"   Added: US {db_unit.us_number} (id={db_unit.id})")

            print("\n2. Retrieving the unit...")
            retrieved = repo.get(1000, "PROJ-001")
            if retrieved:
                print(f"   Found: US {retrieved.us_number} — {retrieved.description}")

            print("\n3. Listing all units...")
            units = repo.list_all("PROJ-001")
            print(f"   Total: {len(units)}")
            for u in units:
                print(f"   - US {u.us_number}: {u.description}")

            print("\n4. Deleting the unit...")
            deleted = repo.delete(1000, "PROJ-001")
            print(f"   Deleted: {deleted}")

            print("\n5. Verifying deletion...")
            units = repo.list_all("PROJ-001")
            print(f"   Total: {len(units)}")

        engine.dispose()

    print("\n" + "=" * 60)
    print("Demo complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()
