import unittest

from tracex.evaluate import generate, score
from tracex.graph import build_evidence_graph
from tracex.links import find_links


def event(event_id, minute):
    return {"event_id": event_id, "timestamp": f"2026-01-01T00:{minute:02}:00Z",
            "event_type": "login", "source_id": f"src-{event_id}",
            "entities": [{"type": "account", "value": "a"}]}


class LinkTests(unittest.TestCase):
    def test_window_is_inclusive_and_explained(self):
        graph = build_evidence_graph([event("e1", 0), event("e2", 10), event("e3", 30)])
        self.assertEqual(len(find_links(graph)), 3)
        links = find_links(graph, 10)
        self.assertEqual([link["events"] for link in links], [("e1", "e2")])
        self.assertEqual(links[0]["shared"], ["account a"])
        self.assertEqual(links[0]["sources"], ("src-e1", "src-e2"))

    def test_generator_is_reproducible_and_scoring_is_right(self):
        self.assertEqual(generate(1), generate(1))
        self.assertEqual(score({(1, 2), (1, 3)}, {(1, 2)})[:2], (0.5, 1.0))


if __name__ == "__main__":
    unittest.main()
