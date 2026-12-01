"""Tests for Harris Matrix rendering."""

import matplotlib
import pytest

matplotlib.use("Agg")

from stratigrapher.models import RelationshipType, StratigraphicRelationship
from stratigrapher.stratigraphy import HarrisMatrix, StratigraphicGraph


def test_draw_creates_png(tmp_path) -> None:
    graph = StratigraphicGraph()
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1000,
            to_us=1001,
            relationship_type=RelationshipType.COVERS,
        )
    )
    output_path = tmp_path / "harris_matrix.png"

    HarrisMatrix(graph).draw(output_path)

    assert output_path.is_file()
    assert output_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_draw_empty_graph_raises() -> None:
    with pytest.raises(ValueError, match="Cannot draw an empty graph"):
        HarrisMatrix(StratigraphicGraph()).draw("unused.png")
