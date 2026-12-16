"""Build a simple evidence graph while retaining source provenance."""
import networkx as nx
from .schema import validate_event


def build_evidence_graph(events: list[dict]) -> nx.Graph:
    graph = nx.Graph()

    for raw_event in events:
        event = validate_event(raw_event)
        event_node = f"event:{event['event_id']}"
        if event_node in graph:
            raise ValueError(f"Duplicate event_id: {event['event_id']}")
        graph.add_node(
            event_node,
            node_type="event",
            event_type=event["event_type"],
            timestamp=event["timestamp"],
            timezone_assumed=event["timezone_assumed"],
            source_id=event["source_id"],
        )

        for entity in event["entities"]:
            entity_node = f"entity:{entity['type']}:{entity['value']}"
            graph.add_node(
                entity_node,
                node_type="entity",
                entity_type=entity["type"],
                value=entity["value"],
            )
            graph.add_edge(
                event_node,
                entity_node,
                relation="involves",
                source_id=event["source_id"],
            )

    return graph


def graph_summary(graph: nx.Graph) -> dict:
    event_count = sum(
        1 for _, data in graph.nodes(data=True)
        if data.get("node_type") == "event"
    )
    entity_count = sum(
        1 for _, data in graph.nodes(data=True)
        if data.get("node_type") == "entity"
    )
    return {
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "events": event_count,
        "entities": entity_count,
        "connected_components": nx.number_connected_components(graph),
    }
