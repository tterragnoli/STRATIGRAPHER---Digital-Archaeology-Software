"""Tests for stratigraphic graph operations."""

from stratigrapher.models import RelationshipType, StratigraphicRelationship
from stratigrapher.stratigraphy import StratigraphicGraph


def test_add_units_and_relationship() -> None:
    graph = StratigraphicGraph()
    graph.add_unit(1000)
    graph.add_unit(1001)
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1000,
            to_us=1001,
            relationship_type=RelationshipType.COVERS,
        )
    )

    assert graph.unit_count() == 2
    assert graph.relationship_count() == 1
    assert graph._graph.edges[1000, 1001]["type"] == "covers"


def test_cycle_detection_and_listing() -> None:
    graph = StratigraphicGraph()
    for us_number in (1, 2, 3):
        graph.add_unit(us_number)
    for source, target in ((1, 2), (2, 3), (3, 1)):
        graph.add_relationship(
            StratigraphicRelationship(
                from_us=source,
                to_us=target,
                relationship_type=RelationshipType.COVERS,
            )
        )

    assert graph.has_cycle()
    assert {frozenset(cycle) for cycle in graph.find_cycles()} == {
        frozenset({1, 2, 3})
    }


def test_acyclic_graph_has_no_cycles() -> None:
    graph = StratigraphicGraph()
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1000,
            to_us=1001,
            relationship_type=RelationshipType.COVERS,
        )
    )

    assert graph.unit_count() == 2
    assert not graph.has_cycle()
    assert graph.find_cycles() == []


def test_topological_order() -> None:
    graph = StratigraphicGraph()
    for us_number in (1000, 1001, 1002):
        graph.add_unit(us_number)
    for source, target in ((1000, 1001), (1001, 1002)):
        graph.add_relationship(
            StratigraphicRelationship(
                from_us=source,
                to_us=target,
                relationship_type=RelationshipType.OVERLIES,
            )
        )

    assert graph.topological_order() == [1000, 1001, 1002]


def test_to_dot() -> None:
    graph = StratigraphicGraph()
    graph.add_unit(1000)
    graph.add_unit(1001)
    graph.add_relationship(
        StratigraphicRelationship(
            from_us=1000,
            to_us=1001,
            relationship_type=RelationshipType.COVERS,
        )
    )

    assert graph.to_dot() == (
        "digraph Stratigraphy {\n"
        "    US1000;\n"
        "    US1001;\n"
        '    US1000 -> US1001 [label="covers"];\n'
        "}"
    )
