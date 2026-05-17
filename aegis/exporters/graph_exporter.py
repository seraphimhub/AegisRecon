"""Graph exporter using NetworkX."""

from __future__ import annotations

from pathlib import Path

import networkx as nx

from aegis.models.results import ScanResult


def export_graph(result: ScanResult, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    graph = nx.DiGraph()
    graph.add_node(result.target, kind="target")
    for asset in result.assets:
        graph.add_edge(result.target, asset.value, kind=asset.asset_type.value)
    for page in result.pages:
        graph.add_node(page.url, kind="page")
        for link in page.links:
            graph.add_edge(page.url, link, kind="link")
    nx.write_graphml(graph, path)
    return path
