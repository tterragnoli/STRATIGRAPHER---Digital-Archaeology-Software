"""Example: generating a Harris Matrix image."""

from pathlib import Path

from stratigrapher.models import RelationshipType, StratigraphicRelationship
from stratigrapher.stratigraphy import HarrisMatrix, StratigraphicGraph


def main() -> None:
    """Build a stratigraphic graph and save its Harris Matrix."""
    graph = StratigraphicGraph()
    for us_number in (1000, 1001, 1002, 1003, 1004):
        graph.add_unit(us_number)

    relationships = (
        (1000, 1001),
        (1000, 1002),
        (1001, 1003),
        (1002, 1004),
    )
    for from_us, to_us in relationships:
        graph.add_relationship(
            StratigraphicRelationship(
                from_us=from_us,
                to_us=to_us,
                relationship_type=RelationshipType.COVERS,
            )
        )

    output_path = Path(__file__).with_name("harris_matrix.png")
    HarrisMatrix(graph).draw(output_path)
    print(f"Harris Matrix saved to {output_path}")


if __name__ == "__main__":
    main()
