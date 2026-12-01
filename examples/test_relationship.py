"""Example: creating and validating StratigraphicRelationship.

This script demonstrates how Pydantic validates stratigraphic
relationships between units.
"""

from pydantic import ValidationError

from stratigrapher.models import (
    RelationshipType,
    StratigraphicRelationship,
)


def main() -> None:
    """Demonstrate the StratigraphicRelationship model."""
    print("=" * 60)
    print("STRATIGRAPHER — StratigraphicRelationship model demo")
    print("=" * 60)

    # --- 1. Valid relationship ---
    print("\n1. Creating a VALID relationship (US 1000 covers US 1001)...")
    rel = StratigraphicRelationship(
        from_us=1000,
        to_us=1001,
        relationship_type=RelationshipType.COVERS,
        notes="Clear stratigraphic contact",
    )
    print(f"   OK: US {rel.from_us} {rel.relationship_type.value} US {rel.to_us}")
    print(f"   Inverse: US {rel.to_us} {rel.inverse_type.value} US {rel.from_us}")

    # --- 2. Self-relationship (invalid) ---
    print("\n2. Trying to create an INVALID relationship (US 1000 covers US 1000)...")
    try:
        StratigraphicRelationship(
            from_us=1000,
            to_us=1000,
            relationship_type=RelationshipType.COVERS,
        )
    except ValidationError as e:
        print("   Validation failed (as expected):")
        for error in e.errors():
            print(f"      - {error['loc']}: {error['msg']}")

    # --- 3. Negative US number (invalid) ---
    print("\n3. Trying to create an INVALID relationship (negative US)...")
    try:
        StratigraphicRelationship(
            from_us=-1,
            to_us=1001,
            relationship_type=RelationshipType.CUTS,
        )
    except ValidationError as e:
        print("   Validation failed (as expected):")
        for error in e.errors():
            print(f"      - {error['loc']}: {error['msg']}")

    # --- 4. Inverse types ---
    print("\n4. Checking inverse types...")
    pairs = [
        (RelationshipType.COVERS, RelationshipType.COVERED_BY),
        (RelationshipType.CUTS, RelationshipType.CUT_BY),
        (RelationshipType.FILLS, RelationshipType.FILLED_BY),
        (RelationshipType.OVERLIES, RelationshipType.UNDERLIES),
        (RelationshipType.ABUTS, RelationshipType.ABUTTED_BY),
        (RelationshipType.ABUTTED_BY, RelationshipType.ABUTS),
        (RelationshipType.SAME_AS, RelationshipType.SAME_AS),
    ]
    for rel_type, expected_inverse in pairs:
        rel = StratigraphicRelationship(
            from_us=1,
            to_us=2,
            relationship_type=rel_type,
        )
        status = "OK" if rel.inverse_type == expected_inverse else "FAIL"
        print(f"   {status}: {rel_type.value} -> {rel.inverse_type.value}")

    print("\n" + "=" * 60)
    print("Demo complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()