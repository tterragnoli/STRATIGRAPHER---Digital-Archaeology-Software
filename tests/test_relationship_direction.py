"""Tests for the direction of stratigraphic relationship edges."""

from stratigrapher.models import RelationshipType, StratigraphicRelationship
from stratigrapher.stratigraphy import StratigraphicGraph


def test_covered_by_points_from_upper_to_lower() -> None:
    graph = StratigraphicGraph()
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=2,
            to_us=1,
            relationship_type=RelationshipType.COVERED_BY,
        )
    )

    assert graph.topological_order() == [1, 2]
    assert graph._graph.edges[1, 2]["type"] == "covers"


def test_inverse_relationships_create_only_one_edge() -> None:
    graph = StratigraphicGraph()
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1,
            to_us=2,
            relationship_type=RelationshipType.COVERS,
        )
    )
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=2,
            to_us=1,
            relationship_type=RelationshipType.COVERED_BY,
        )
    )

    assert graph.relationship_count() == 1
    assert not graph.has_cycle()
    assert graph._graph.edges[1, 2]["type"] == "covers"


def test_abuts_points_from_later_to_earlier() -> None:
    graph = StratigraphicGraph()
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1,
            to_us=2,
            relationship_type=RelationshipType.ABUTS,
        )
    )

    assert graph.topological_order() == [1, 2]
    assert graph._graph.edges[1, 2]["type"] == "abuts"


def test_abutted_by_points_from_later_to_earlier() -> None:
    graph = StratigraphicGraph()
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=2,
            to_us=1,
            relationship_type=RelationshipType.ABUTTED_BY,
        )
    )

    assert graph.topological_order() == [1, 2]
    assert graph._graph.edges[1, 2]["type"] == "abuts"


def test_abuts_and_abutted_by_create_only_one_edge() -> None:
    graph = StratigraphicGraph()
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1,
            to_us=2,
            relationship_type=RelationshipType.ABUTS,
        )
    )
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=2,
            to_us=1,
            relationship_type=RelationshipType.ABUTTED_BY,
        )
    )

    assert graph.relationship_count() == 1
    assert not graph.has_cycle()
    assert graph._graph.edges[1, 2]["type"] == "abuts"


def test_same_as_adds_units_without_an_edge() -> None:
    graph = StratigraphicGraph()
    for from_us, to_us in ((1, 2), (2, 1)):
        graph.add_relationship(
            StratigraphicRelationship(
                from_us=from_us,
                to_us=to_us,
                relationship_type=RelationshipType.SAME_AS,
            )
        )

    assert set(graph._graph.nodes) == {1, 2}
    assert graph.relationship_count() == 0
    assert not graph.has_cycle()


def test_opposing_covers_relationships_are_a_cycle() -> None:
    graph = StratigraphicGraph()
    for from_us, to_us in ((1, 2), (2, 1)):
        graph.add_relationship(
            StratigraphicRelationship(
                from_us=from_us,
                to_us=to_us,
                relationship_type=RelationshipType.COVERS,
            )
        )

    assert graph.has_cycle()
