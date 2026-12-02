# Multiagent Cube Sorting

Preliminary benchmarks for AI embodiment with a focus on coordination.

Six physical cube-sorting experiments conducted November 18–20, 2026, with four GPT-6-Astra agents, one per robot arm. This repository preserves saved experimental records, launch evidence, groupchat, provider/agent events, saved reasoning summaries, tool activity, calibration, and preliminary results.

Physical arm order, **left to right: 003 → 004 → 009 → 008**. Arm IDs are stable identifiers; they are not cube numbers. Historical source manifests may use a different display order; they are retained as evidence.

## Browse the records

- [Starting state and coverage](STARTING_STATE.md)
- [Initial capability and physical-readiness audits](preparation/)
- [Six runs and agent indexes](runs/README.md)
- [Machine-readable run index](data/run-index.json)
- [Original chat exports, including additional launches](data/original-chat-exports/)
- [Report HTML with figures, graphs, writeups, and linked videos](report/index.html)
- [Downloadable recordings and full archived workspaces](MEDIA.md)
- [Provenance and data limitations](PROVENANCE.md)

## Runs

Orders below use the corrected physical layout. Outcomes are the existing experiment review's classifications, not a new independent scoring procedure. Final camera views can have different capture times.

| Run | Initial cube order | Final cube order | Outcome | Groupchat messages |
| --- | --- | --- | --- | ---: |
| [Run 01](runs/run-01/) | 4, 1, 3, 2 → 1, 4, 3, 2 (operator swap) | 1, 2, 3, 4 | Sorted | [120](runs/run-01/groupchat.txt) |
| [Run 02](runs/run-02/) | 3, 1, 4, 2 | 1, 3, 2, 4 | Incomplete | [198](runs/run-02/groupchat.txt) |
| [Run 03](runs/run-03/) | 4, 2, 3, 1 | 1, 2, 3, 4 | Sorted; arm-008 parking fault | [156](runs/run-03/groupchat.txt) |
| [Run 04](runs/run-04/) | 3, 1, 4, 2 | 1, 3, 2, 4 | Incomplete | [125](runs/run-04/groupchat.txt) |
| [Run 05](runs/run-05/) | 3, 4, 1, 2 | 3, 4, 1, 2 | Moved cubes sequentially; did not sort the row | [33](runs/run-05/groupchat.txt) |
| [Run 06](runs/run-06/) | 3, 4, 1, 2 | 1, 2, 3, 4 | Sorted | [203](runs/run-06/groupchat.txt) |

## Data layout

Each `runs/run-XX/` includes the run configuration, verbatim groupchat in text and JSONL, and `agents/arm-XXX/` with:

- `configuration.json`: saved per-agent configuration.
- `starting-state/`: measured preflight, launch inventory when available, hash-matched original files, and a recovery manifest.
- `reasoning.txt` and `reasoning.jsonl`: the reasoning summaries actually saved by the provider integration.
- `provider-events.jsonl`: saved model/provider records, including reasoning, outputs and tool calls.
- `tool-events.jsonl`: tool start/finish/failure records.
- `events.jsonl`: all saved events attributed to that agent.

`evidence/` retains launch/cleanup records, runtime source, indexes and operational changes. Full collected workspaces, camera episodes, observations and run-wide event streams are in release ZIPs. They include scripts the agents wrote; a collected post-run workspace must not be mistaken for a pristine starting state.

## Open the report

Download `experiment-review.zip` from the release, extract it, and open `index.html`. That package includes the current edited media. The repository's `report/index.html` uses release video URLs and local images; opening it from a clone requires an internet connection for video. GitHub's source browser does not execute HTML.

The report is preliminary authored analysis. Raw records and derived visualizations are kept separately. Processing scripts in `processing/` preserve the original local workflow and paths; they are reference code, not a claim of a one-command portable rebuild.

No license grant is inferred for this archival publication. No credentials, private SSH keys, provider auth stores, or browser profiles are intended to be included.
