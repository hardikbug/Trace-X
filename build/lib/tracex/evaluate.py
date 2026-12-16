"""Compare plain shared-entity linking with time-window linking on synthetic data."""
import random
from datetime import datetime, timedelta, timezone
from itertools import combinations

from .graph import build_evidence_graph
from .links import find_links


def generate(seed: int, missing: float = 0.0, incidents: int = 100):
    """Return events and the true linked pairs. All values are invented.

    Each incident is 2-5 events by one account, 1-10 minutes apart, over 30 days.
    Accounts (60) are reused across incidents and IPs (20) are shared by many.
    `missing` is the chance that an event has lost its account.
    """
    rng = random.Random(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    events, truth = [], set()
    for number in range(incidents):
        time = start + timedelta(minutes=rng.uniform(0, 30 * 24 * 60))
        account, ip = f"acct-{rng.randrange(60)}", f"10.0.0.{rng.randrange(1, 21)}"
        ids = []
        for step in range(rng.randint(2, 5)):
            event_id = f"i{number:03}-{step}"
            entities = []
            if rng.random() >= missing:
                entities.append({"type": "account", "value": account})
            if rng.random() < 0.5:
                entities.append({"type": "ip", "value": ip})
            events.append({"event_id": event_id, "timestamp": time.isoformat(),
                           "event_type": "activity", "entities": entities,
                           "source_id": f"synthetic-{event_id}"})
            ids.append(event_id)
            time += timedelta(minutes=rng.uniform(1, 10))
        truth.update(combinations(ids, 2))
    return events, truth


def score(found: set, truth: set) -> tuple[float, float, float]:
    """Precision, recall and F1 over event pairs."""
    hits = len(found & truth)
    precision = hits / len(found) if found else 0.0
    recall = hits / len(truth) if truth else 0.0
    total = precision + recall
    return precision, recall, 2 * precision * recall / total if total else 0.0


def evaluate(missing: float, window: float | None, seeds=range(20)):
    results = []
    for seed in seeds:
        events, truth = generate(seed, missing)
        links = find_links(build_evidence_graph(events), window)
        results.append(score({link["events"] for link in links}, truth))
    return tuple(sum(column) / len(results) for column in zip(*results))


def main():
    print("| Missing accounts | Method | Precision | Recall | F1 |")
    print("|---|---|---|---|---|")
    for missing in (0.0, 0.2, 0.4):
        for window in (None, 5, 15, 30, 60, 240):
            name = "shared entity only" if window is None else f"{window}-minute window"
            p, r, f = evaluate(missing, window)
            print(f"| {missing:.0%} | {name} | {p:.2f} | {r:.2f} | {f:.2f} |")


if __name__ == "__main__":
    main()
