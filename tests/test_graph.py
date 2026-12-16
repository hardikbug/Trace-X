import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from tracex.demo import main
from tracex.graph import build_evidence_graph, graph_summary


def event(**changes):
    base = {"event_id": "e1", "timestamp": "2026-01-01T00:00:00Z",
            "event_type": "login", "source_id": "source-1",
            "entities": [{"type": "account", "value": "acct-1"}]}
    return {**base, **changes}


def run(*argv):
    with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
        return main(list(argv))


class EvidenceGraphTests(unittest.TestCase):
    def test_builds_nodes_and_provenance_edges(self):
        graph = build_evidence_graph([event()])
        edge = graph["event:e1"]["entity:account:acct-1"]
        self.assertEqual(edge["source_id"], "source-1")
        self.assertEqual(graph_summary(graph)["events"], 1)

    def test_rejects_bad_input(self):
        bad = [{"event_id": "x"}, "text", event(timestamp=5), event(source_id=" "),
               event(entities=[{"type": "ip", "value": "999.1.1.1"}]),
               event(entities=[{"type": "a:b", "value": "c"}])]
        for item in bad:
            with self.subTest(item=item), self.assertRaises(ValueError):
                build_evidence_graph([item])

    def test_rejects_duplicate_event_id(self):
        with self.assertRaises(ValueError):
            build_evidence_graph([event(), event(source_id="source-2")])

    def test_normalizes_time_and_marks_assumption(self):
        graph = build_evidence_graph([event(timestamp="2026-01-01T05:30:00")])
        node = graph.nodes["event:e1"]
        self.assertTrue(node["timezone_assumed"])
        self.assertEqual(node["timestamp"], "2026-01-01T05:30:00+00:00")

    def test_cli_exports_sample_and_reports_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "report.json"
            self.assertEqual(run("-o", str(out)), 0)
            self.assertEqual(json.loads(out.read_text())["summary"]["events"], 3)
            self.assertEqual(run(str(Path(folder) / "missing.json")), 1)
            self.assertEqual(run(str(out), "-o", str(out)), 1)


if __name__ == "__main__":
    unittest.main()
