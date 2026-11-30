"""Example: creating and validating a StratigraphicUnit.

This script demonstrates how Pydantic validates archaeological data.
It is NOT a unit test — it is a demonstration for learning purposes.
"""

from datetime import date

from pydantic import ValidationError

from stratigrapher.models import StratigraphicType, StratigraphicUnit


def main() -> None:
    """Demonstrate the StratigraphicUnit model."""
    print("=" * 60)
    print("STRATIGRAPHER — StratigraphicUnit model demo")
    print("=" * 60)

    # --- 1. Valid unit ---
    print("\n1. Creating a VALID stratigraphic unit...")
    us_1000 = StratigraphicUnit(
        us_number=1000,
        project_id="PROJ-001",
        site="Example Site",
        area="Area A",
        description="Compact brown layer with ceramic fragments",
        stratigraphic_type=StratigraphicType.LAYER,
        composition="Sandy clay",
        color="Brown",
        consistency="Compact",
        dimensions="2m x 1.5m",
        depth=0.45,
        elevation=120.5,
        excavation_date=date(2026, 11, 30),
        excavator="Tommaso Terragnoli",
        interpretation="Possible floor level",
        notes="Sample taken for micromorphology",
    )
    print(f"   OK: Created US {us_1000.us_number}")
    print(f"   Type: {us_1000.stratigraphic_type.value}")
    print(f"   Description: {us_1000.description}")

    # --- 2. Invalid unit: missing required field ---
    print("\n2. Trying to create an INVALID unit (missing description)...")
    try:
        StratigraphicUnit(
            us_number=1001,
            project_id="PROJ-001",
            site="Example Site",
            stratigraphic_type=StratigraphicType.LAYER,
        )
    except ValidationError as e:
        print("   Validation failed (as expected):")
        for error in e.errors():
            print(f"      - {error['loc']}: {error['msg']}")

    # --- 3. Invalid unit: negative US number ---
    print("\n3. Trying to create an INVALID unit (negative US number)...")
    try:
        StratigraphicUnit(
            us_number=-5,
            project_id="PROJ-001",
            site="Example Site",
            description="Test",
            stratigraphic_type=StratigraphicType.LAYER,
        )
    except ValidationError as e:
        print("   Validation failed (as expected):")
        for error in e.errors():
            print(f"      - {error['loc']}: {error['msg']}")

    print("\n" + "=" * 60)
    print("Demo complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()