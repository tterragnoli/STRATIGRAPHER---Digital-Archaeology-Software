"""Hierarchical Harris Matrix layout, with later units above earlier units."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx

from stratigrapher.stratigraphy.stratigraphic_graph import StratigraphicGraph


class HarrisMatrix:
    """Render a stratigraphic graph as a hierarchical Harris Matrix."""

    def __init__(self, graph: StratigraphicGraph) -> None:
        """Store the stratigraphic graph to render."""
        self._graph = graph

    def draw(self, output_path: Path | str) -> None:
        """Draw the graph and save the Harris Matrix image."""
        nx_graph = self._graph._graph
        if nx_graph.number_of_nodes() == 0:
            raise ValueError("Cannot draw an empty graph")

        pos = self._compute_layout(nx_graph)
        fig, ax = plt.subplots(figsize=(10, 8))
        try:
            nx.draw_networkx(
                nx_graph,
                pos=pos,
                ax=ax,
                with_labels=True,
                labels={n: f"US {n}" for n in nx_graph.nodes},
                node_color="lightblue",
                node_size=2000,
                font_size=10,
                font_weight="bold",
                arrows=True,
                arrowsize=20,
                edge_color="gray",
            )
            ax.set_title("Harris Matrix", fontsize=16, fontweight="bold")
            ax.axis("off")
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches="tight")
        finally:
            plt.close(fig)

    def _compute_layout(self, nx_graph: nx.DiGraph) -> dict:
        """Place units by topological level, or use a spring layout if cyclic."""
        try:
            order = list(nx.topological_sort(nx_graph))
        except nx.NetworkXUnfeasible:
            return nx.spring_layout(nx_graph, seed=42)

        levels: dict[int, int] = {}
        for node in order:
            predecessors = list(nx_graph.predecessors(node))
            levels[node] = (
                max(levels[predecessor] for predecessor in predecessors) + 1
                if predecessors
                else 0
            )

        by_level: dict[int, list[int]] = {}
        for node, level in levels.items():
            by_level.setdefault(level, []).append(node)

        pos: dict[int, tuple[float, float]] = {}
        for level, nodes in by_level.items():
            for index, node in enumerate(nodes):
                x = index - (len(nodes) - 1) / 2
                pos[node] = (x, -level)
        return pos
