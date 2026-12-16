"""Command-line entry point for TRACE-X."""
import argparse
import json
import sys
from importlib.resources import files
from pathlib import Path

import networkx as nx

from .graph import build_evidence_graph, graph_summary
from .links import explain, find_links


def print_simple(graph: nx.Graph) -> None:
    """Explain in plain English which records are linked, and by what."""
    def when(node):
        return graph.nodes[node]["timestamp"]

    groups = []
    for component in nx.connected_components(graph):
        events = sorted((n for n in component
                         if graph.nodes[n]["node_type"] == "event"), key=when)
        if events:
            groups.append((events, component))
    groups.sort(key=lambda group: when(group[0][0]))

    total = sum(len(events) for events, _ in groups)
    print(f"TRACE-X checked {total} record(s) and found {len(groups)} separate group(s).")
    for number, (events, component) in enumerate(groups, 1):
        print(f"\nGroup {number}")
        for node in events:
            data = graph.nodes[node]
            time = data["timestamp"][:19].replace("T", " ")
            kind = data["event_type"].replace("_", " ")
            print(f"  {time} UTC  {kind}  ({node.removeprefix('event:')})")
            if data["timezone_assumed"]:
                print("    Note: no time zone was given, so UTC was assumed.")
        shared = [f"{graph.nodes[n]['entity_type']} {graph.nodes[n]['value']}"
                  for n in graph if n in component
                  and graph.nodes[n]["node_type"] == "entity" and graph.degree(n) > 1]
        if shared:
            print(f"  Linked by: {', '.join(shared)}")
        elif len(events) == 1:
            print("  Not linked to any other record.")
    print("\nA link is a lead to check, not proof of who did anything.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tracex", description=__doc__)
    parser.add_argument("input", nargs="?", type=Path,
                        help="JSON file of events (default: bundled synthetic sample)")
    parser.add_argument("-o", "--output", type=Path,
                        help="write summary and graph to this JSON file")
    parser.add_argument("-d", "--details", action="store_true",
                        help="show the full technical output")
    parser.add_argument("-w", "--window", type=float, metavar="MINUTES",
                        help="explain links between events this close in time")
    args = parser.parse_args(argv)

    try:
        source = args.input or files("tracex") / "data" / "sample_events.json"
        events = json.loads(source.read_text(encoding="utf-8-sig"))
        if not isinstance(events, list):
            raise ValueError("Input must be a JSON list of events")
        graph = build_evidence_graph(events)
        summary = graph_summary(graph)
        if args.output:
            if args.input and args.output.resolve() == args.input.resolve():
                raise ValueError("Output must not overwrite the input evidence")
            report = {"summary": summary,
                      "graph": nx.node_link_data(graph, edges="links")}
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    except (OSError, ValueError) as error:
        print(f"tracex: error: {error}", file=sys.stderr)
        return 1

    if args.window is not None:
        links = find_links(graph, args.window)
        print(f"{len(links)} link(s) within {args.window:g} minute(s)")
        for link in links:
            print(f"- {explain(link)}")
        print("A link is a lead to check, not proof of who did anything.")
        return 0

    if not args.details:
        print_simple(graph)
        return 0

    print("TRACE-X | Evidence graph")
    print(json.dumps(summary, indent=2))
    print("\nNodes:")
    for node, attributes in graph.nodes(data=True):
        print(f"- {node}: {attributes}")
    return 0
