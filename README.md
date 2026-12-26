# How stable are mental model networks?

Two similarity cutoffs produced the same three clusters of nine fictional diagrams. Removing a single connection changed the grouping in **12 of 42 trials at 0.45** and **18 of 42 at 0.55**. A perfect match to the original labels can hide sensitivity to missing information.

![Raw and aligned similarities](similarity_heatmaps.png)

## Experiment

Each diagram describes how an AI assistant might answer a question. The three designed families emphasize retrieval, a learned model, or both. A dictionary maps labels like “prompt” and “user question” to the same concept. Directed edges preserve the difference between A → B and B → A.

For each of 36 pairs, the Jaccard score divides shared edges by all distinct edges in the pair. Average similarity within families rose from 0.000 to 0.768 after alignment. Between families it rose from 0.081 to 0.249. Complete-link clustering merges groups only when every cross-group pair meets the cutoff.

![Consensus networks at 0.55](consensus_networks.png)

## What happens when a connection is missing?

At each cutoff, remove one aligned edge from one diagram, recompute the partition, then restore the edge. Repeat for every edge occurrence. A change means that at least one pair switched between being grouped together and being separated. The comparison uses the intact partition at the same cutoff.

| Cutoff | Original groups | Changed partitions out of 42 |
|---:|---:|---:|
| 0.35 | 2 | 18 |
| 0.45 | 3 | 12 |
| 0.55 | 3 | 18 |
| 0.65 | 5 | 16 |
| 0.75 | 5 | 34 |

[Inspect all 210 trials](edge_deletions.csv). These are dependent perturbations of nine diagrams. They cannot establish an optimal cutoff for real participants. The dictionary was designed with the examples in view. Edge overlap also ignores isolated nodes. A follow-up could compare independent human annotations with the fixed dictionary.

## Reproduce

Use Python 3.12 in a fresh virtual environment. The six tests and deletion sweep use the standard library. The plots require the pinned packages.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python analyze.py
python sensitivity.py
```

The scripts regenerate figures, matrices, cluster summaries and trial records in results/. The two figures and trial table at the repository root are reference copies.

## Provenance

An AI coding assistant generated the Python implementation, synthetic examples and documentation and ran the experiments for this learning project. No participant data were collected.
