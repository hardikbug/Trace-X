"""Explainable, rule-based links between events (no machine learning)."""
from datetime import datetime
from itertools import combinations

import networkx as nx


def find_links(graph: nx.Graph, window_minutes: float | None = None) -> list[dict]:
    """Link two events that share an entity, optionally only if close in time."""
    shared: dict[tuple, list[str]] = {}
    for node, data in graph.nodes(data=True):
        if data["node_type"] == "entity":
            for pair in combinations(sorted(graph[node]), 2):
                shared.setdefault(pair, []).append(
                    f"{data['entity_type']} {data['value']}")

    links = []
    for (first, second), entities in shared.items():
        a, b = graph.nodes[first], graph.nodes[second]
        gap = abs((datetime.fromisoformat(b["timestamp"])
                   - datetime.fromisoformat(a["timestamp"])).total_seconds()) / 60
        if window_minutes is None or gap <= window_minutes:
            links.append({
                "events": (first.removeprefix("event:"), second.removeprefix("event:")),
                "shared": sorted(entities),
                "gap_minutes": gap,
                "sources": (a["source_id"], b["source_id"]),
            })
    return sorted(links, key=lambda link: link["events"])


def explain(link: dict) -> str:
    first, second = link["events"]
    return (f"{first} <-> {second}: both mention {', '.join(link['shared'])}, "
            f"{link['gap_minutes']:g} minute(s) apart "
            f"(records: {', '.join(link['sources'])})")
