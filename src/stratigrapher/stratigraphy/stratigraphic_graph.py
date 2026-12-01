"""Directed graph operations for archaeological stratigraphic relationships."""

from __future__ import annotations

import networkx as nx

from stratigrapher.models import RelationshipType, StratigraphicRelationship


class StratigraphicGraph:
    """Represent stratigraphic units and relationships as a directed graph."""

    def __init__(self) -> None:
        """Initialize an empty stratigraphic graph."""
        self._graph: nx.DiGraph = nx.DiGraph()

    def add_unit(self, us_number: int) -> None:
        """Add a stratigraphic unit node to the graph."""
        self._graph.add_node(us_number)

    def add_relationship(self, relationship: StratigraphicRelationship) -> None:
        """Add units and record an upper-to-lower edge when order is known."""
        from_us = relationship.from_us
        to_us = relationship.to_us
        relationship_type = relationship.relationship_type
        self.add_unit(from_us)
        self.add_unit(to_us)

        if relationship_type in {
            RelationshipType.COVERED_BY,
            RelationshipType.CUT_BY,
            RelationshipType.FILLED_BY,
            RelationshipType.UNDERLIES,
        }:
            self._graph.add_edge(
                to_us,
                from_us,
                type=relationship.inverse_type.value,
            )
        elif relationship_type not in {
            RelationshipType.SAME_AS,
            RelationshipType.ABUTS,
        }:
            self._graph.add_edge(
                from_us,
                to_us,
                type=relationship_type.value,
            )

    def has_cycle(self) -> bool:
        """Return whether the graph contains a directed cycle."""
        return not nx.is_directed_acyclic_graph(self._graph)

    def find_cycles(self) -> list[list[int]]:
        """Return the simple directed cycles in the graph."""
        return list(nx.simple_cycles(self._graph))

    def topological_order(self) -> list[int]:
        """Return units in topological order."""
        return list(nx.topological_sort(self._graph))

    def unit_count(self) -> int:
        """Return the number of unit nodes in the graph."""
        return self._graph.number_of_nodes()

    def relationship_count(self) -> int:
        """Return the number of relationship edges in the graph."""
        return self._graph.number_of_edges()

    def to_dot(self) -> str:
        """Export nodes and relationship edges in Graphviz DOT format."""
        lines = ["digraph Stratigraphy {"]
        lines.extend(f"    US{us_number};" for us_number in self._graph.nodes)
        lines.extend(
            f'    US{from_us} -> US{to_us} [label="{attributes["type"]}"];'
            for from_us, to_us, attributes in self._graph.edges(data=True)
        )
        lines.append("}")
        return "\n".join(lines)
