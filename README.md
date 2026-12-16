# TRACE-X
**Trustworthy Reconstruction and Analysis of Cyber Evidence using Explainable Temporal Graphs**

TRACE-X is an early-stage research prototype exploring how multiple digital-evidence records can be organized into a time-aware graph to support cyber-incident investigation.

> **Project status:** Initial prototype / active development. The current version builds a graph from synthetic evidence records. It does not establish criminal attribution, prove that two events share an actor, or replace a trained investigator.

## Research question

Can provenance-aware temporal graph representations help investigators explore relationships across heterogeneous cyber-evidence sources while keeping every generated relationship traceable and appropriately uncertain?

## Current scope

- Load structured, synthetic evidence-event records.
- Validate required fields and normalize timestamps.
- Represent events and entities as a NetworkX graph.
- Preserve source-record identifiers on graph relationships.
- Export a basic graph summary for inspection.

## Planned research extensions

1. Multi-source ingestion (CSV, JSON and selected forensic exports).
2. Temporal graph queries and incident timelines.
3. Baseline anomaly detection and graph-based methods.
4. Explainable findings with evidence provenance and uncertainty.
5. Robustness experiments using missing, noisy and deliberately misleading synthetic evidence.
6. Evaluation against transparent baseline methods.

These are planned features, not claims about the current implementation.

## Repository structure

```text
TRACE-X/
├── .github/workflows/ci.yml
├── src/tracex/
│   ├── data/sample_events.json
│   ├── __init__.py
│   ├── __main__.py
│   ├── schema.py
│   ├── graph.py
│   └── demo.py
├── tests/test_graph.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── LICENSE
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Quick start

Requires Python 3.10 or newer. Run these from the project folder.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install .
tracex                                  # bundled synthetic sample
tracex events.json -o output/report.json
tracex --window 10                      # explained, time-aware links
python -m tracex.evaluate               # reproduce the evaluation
tracex --details                        # full technical output
python -m unittest discover -s tests -v
```

### Docker

```bash
docker build -t tracex .
docker run --rm tracex
# your own synthetic file (macOS/Linux shell):
docker run --rm -v "$PWD:/work:ro" tracex /work/events.json
```

TRACE-X is a command-line batch tool. It has no web server or API.

Time-window linking and a synthetic evaluation are implemented; see [REPORT.md](REPORT.md). No machine learning is used.

## Data format

Each event is a JSON object with:
- `event_id`: unique event identifier
- `timestamp`: ISO-8601 timestamp
- `event_type`: event category
- `entities`: entities observed in the event
- `source_id`: identifier for the source record

Duplicate `event_id` values and invalid IP addresses are rejected. Entity types and domains are lowercased. Timestamps without an offset are read as UTC and flagged `timezone_assumed`.

Example:

```json
{
  "event_id": "evt-001",
  "timestamp": "2026-01-10T10:15:00Z",
  "event_type": "login",
  "entities": [
    {"type": "account", "value": "account-A"},
    {"type": "ip", "value": "192.0.2.10"}
  ],
  "source_id": "synthetic-log-001"
}
```

The IP address above belongs to the documentation range and is not a real target.

## Research and safety principles

- **Synthetic by default:** sample data is fictional and intended for development.
- **Provenance:** generated relationships retain the source event identifiers that support them.
- **No automatic attribution:** shared entities or temporal proximity are leads for review, not proof of common ownership or wrongdoing.
- **Reproducibility:** experiments should document datasets, preprocessing, parameters and evaluation metrics.
- **Privacy:** do not commit personal, confidential, law-enforcement or otherwise restricted evidence.

## Limitations

The current prototype uses simple entity co-occurrence to create graph edges. It does not perform machine learning, causal inference, attribution, or forensic validation. Those require separate design, implementation and evaluation.

## Contributing

Issues and research suggestions are welcome. Please avoid uploading real personal or confidential evidence.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
