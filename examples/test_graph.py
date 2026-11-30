"""Example: building and validating a stratigraphic graph.

This script demonstrates how to build a stratigraphic graph
and detect cycles (contradictory relationships).
"""

from stratigrapher.models import RelationshipType, StratigraphicRelationship
from stratigrapher.stratigraphy import StratigraphicGraph


def main() -> None:
    """Demonstrate the StratigraphicGraph class."""
    print("=" * 60)
    print("STRATIGRAPHER — StratigraphicGraph demo")
    print("=" * 60)

    # --- 1. Build a valid graph ---
    print("\n1. Building a VALID stratigraphic graph...")
    graph = StratigraphicGraph()

    # Add units
    for us in [1000, 1001, 1002, 1003]:
        graph.add_unit(us)

    # Add relationships (later -> earlier)
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1000,
            to_us=1001,
            relationship_type=RelationshipType.COVERS,
        )
    )
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1001,
            to_us=1002,
            relationship_type=RelationshipType.COVERS,
        )
    )
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1002,
            to_us=1003,
            relationship_type=RelationshipType.CUTS,
        )
    )

    print(f"   Units: {graph.unit_count()}")
    print(f"   Relationships: {graph.relationship_count()}")
    print(f"   Has cycle: {graph.has_cycle()}")
    print(f"   Topological order: {graph.topological_order()}")

    # --- 2. Detect a cycle ---
    print("\n2. Adding a CONTRADICTORY relationship (cycle)...")
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1003,
            to_us=1000,
            relationship_type=RelationshipType.COVERS,
        )
    )
    print(f"   Has cycle: {graph.has_cycle()}")
    print(f"   Cycles found: {graph.find_cycles()}")

    # --- 3. Export to DOT ---
    print("\n3. Exporting to DOT format...")
    print(graph.to_dot())

    print("\n" + "=" * 60)
    print("Demo complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()