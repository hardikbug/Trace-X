# TRACE-X: time-aware, explainable evidence linking

## Question
Does adding a time window to shared-entity linking reduce false links between cyber-evidence events?

## Method
Two events are linked if they share an entity. The window method also requires them to be within N minutes. Every link reports the shared entity, time gap and source records. This is rule-based, not machine learning.

## Experiment
Each run has 100 invented incidents of 2-5 events, 1-10 minutes apart, over 30 days. 60 accounts are reused across incidents and 20 IP addresses are shared. A correct link joins two events from the same incident. Scores are means over 20 random seeds. "Missing" is the chance an event loses its account.

## Results
| Missing accounts | Method | Precision | Recall | F1 |
|---|---|---|---|---|
| 0% | shared entity only | 0.22 | 1.00 | 0.36 |
| 0% | 5-minute window | 0.99 | 0.25 | 0.40 |
| 0% | 15-minute window | 0.99 | 0.83 | 0.90 |
| 0% | 30-minute window | 0.99 | 1.00 | 0.99 |
| 0% | 60-minute window | 0.99 | 1.00 | 0.99 |
| 0% | 240-minute window | 0.96 | 1.00 | 0.98 |
| 20% | shared entity only | 0.21 | 0.74 | 0.32 |
| 20% | 5-minute window | 0.99 | 0.18 | 0.31 |
| 20% | 15-minute window | 0.99 | 0.61 | 0.76 |
| 20% | 30-minute window | 0.99 | 0.74 | 0.85 |
| 20% | 60-minute window | 0.99 | 0.74 | 0.85 |
| 20% | 240-minute window | 0.96 | 0.74 | 0.84 |
| 40% | shared entity only | 0.19 | 0.53 | 0.28 |
| 40% | 5-minute window | 0.99 | 0.13 | 0.23 |
| 40% | 15-minute window | 0.99 | 0.44 | 0.61 |
| 40% | 30-minute window | 0.99 | 0.53 | 0.69 |
| 40% | 60-minute window | 0.99 | 0.53 | 0.69 |
| 40% | 240-minute window | 0.96 | 0.53 | 0.69 |

Reproduce with `python -m tracex.evaluate`.

## Findings
- Plain matching has low precision (0.19-0.22): reused accounts and shared IPs join unrelated events.
- A 30-minute window raises precision to 0.99 while keeping the recall of plain matching.
- A 5-minute window misses most true links.
- Missing accounts lower recall for every method; a time window cannot recover them.

## Limitations
- The data is synthetic and its short incidents favour time windows. These scores say nothing about real cases.
- The windows were compared on the same generator, with no separate tuning and test design.
- Real incidents can last weeks, clocks can be wrong, and attackers can plant misleading records. None of this is tested.
- Only direct pairs are scored.

## Future work
Slow, long-running incidents; clock errors; planted false records; public datasets; a learned baseline; graph drawing.

## Contribution and AI assistance
_To be completed by the student: what you did yourself, and which AI help you used (Claude was used to write and restructure code, tests and this report)._
