# Page Replacement — Simulation Results

![Page Replacement Belady Anomaly (4 Frames FIFO)](../screenshots/page-replacement.png)

## Workload 1: Belady's Anomaly

- **Reference String:** `[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]` (12 references)
- **Scenario JSONs (GUI v1):** [pages-belady-3frames.json](exports/pages-belady-3frames.json) · [pages-belady-4frames.json](exports/pages-belady-4frames.json)
- **CLI Sample (4 frames):** [samples/belady.json](../../samples/belady.json)

### Algorithm Comparison Across Frame Counts

Exported CSV (3 frames): [pages-belady-3frames-comparison.csv](exports/pages-belady-3frames-comparison.csv) · Exported CSV (4 frames): [pages-belady-4frames-comparison.csv](exports/pages-belady-4frames-comparison.csv)

| Algorithm | 3 Frames: Faults | 3 Frames: Hits | 3 Frames: Hit Ratio | 4 Frames: Faults | 4 Frames: Hits | 4 Frames: Hit Ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **FIFO** | **9** | 3 | 0.250 | **10** | 2 | 0.167 |
| **LRU** | 10 | 2 | 0.167 | 8 | 4 | 0.333 |
| **Optimal** | 7 | 5 | 0.417 | 6 | 6 | 0.500 |

### FIFO Trace — 3 Frames (9 Faults)

| Step | Page | Result | Evicted | Physical Frames |
| ---: | ---: | --- | ---: | --- |
| 1 | 1 | FAULT | — | `[1, —, —]` |
| 2 | 2 | FAULT | — | `[1, 2, —]` |
| 3 | 3 | FAULT | — | `[1, 2, 3]` |
| 4 | 4 | FAULT | 1 | `[4, 2, 3]` |
| 5 | 1 | FAULT | 2 | `[4, 1, 3]` |
| 6 | 2 | FAULT | 3 | `[4, 1, 2]` |
| 7 | 5 | FAULT | 4 | `[5, 1, 2]` |
| 8 | 1 | HIT | — | `[5, 1, 2]` |
| 9 | 2 | HIT | — | `[5, 1, 2]` |
| 10 | 3 | FAULT | 1 | `[5, 3, 2]` |
| 11 | 4 | FAULT | 2 | `[5, 3, 4]` |
| 12 | 5 | HIT | — | `[5, 3, 4]` |

### FIFO Trace — 4 Frames (10 Faults)

| Step | Page | Result | Evicted | Physical Frames |
| ---: | ---: | --- | ---: | --- |
| 1 | 1 | FAULT | — | `[1, —, —, —]` |
| 2 | 2 | FAULT | — | `[1, 2, —, —]` |
| 3 | 3 | FAULT | — | `[1, 2, 3, —]` |
| 4 | 4 | FAULT | — | `[1, 2, 3, 4]` |
| 5 | 1 | HIT | — | `[1, 2, 3, 4]` |
| 6 | 2 | HIT | — | `[1, 2, 3, 4]` |
| 7 | 5 | FAULT | 1 | `[5, 2, 3, 4]` |
| 8 | 1 | FAULT | 2 | `[5, 1, 3, 4]` |
| 9 | 2 | FAULT | 3 | `[5, 1, 2, 4]` |
| 10 | 3 | FAULT | 4 | `[5, 1, 2, 3]` |
| 11 | 4 | FAULT | 5 | `[4, 1, 2, 3]` |
| 12 | 5 | FAULT | 1 | `[4, 5, 2, 3]` |

---

## Workload 2: Locality of Reference (`samples/baseline.json`)

- **Reference String:** `[7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]` (13 references, `3` frames)
- **Sample Input:** [samples/baseline.json](../../samples/baseline.json)

| Algorithm | Faults | Hits | Hit Ratio | Fault Ratio |
| --- | ---: | ---: | ---: | ---: |
| **FIFO** | 10 | 3 | 0.231 | 0.769 |
| **LRU** | 9 | 4 | 0.308 | 0.692 |
| **Optimal** | 7 | 6 | 0.462 | 0.538 |

## What These Results Demonstrate

- **Belady's anomaly:** Increasing memory from 3 to 4 frames causes FIFO faults to **increase from 9 to 10** because FIFO does not satisfy the stack (inclusion) property.
- **Stack algorithms:** Both **LRU** and **Optimal** satisfy the stack property, so adding a frame strictly reduces or preserves faults (`10 -> 8` for LRU, `7 -> 6` for Optimal).
- **Optimal lower bound:** Optimal provides the theoretical offline minimum (`7` faults on Locality of Reference, `7`/`6` on the Belady string) by evicting the resident page with the farthest future reference.

## Reproduce Locally

1. Open **Page Replacement** in the GUI, select **Belady's anomaly**, choose **FIFO**, and run with `3` frames (`9` faults), then change **Physical frames** to `4` and run again (`10` faults).
2. Or import [pages-belady-3frames.json](exports/pages-belady-3frames.json) and [pages-belady-4frames.json](exports/pages-belady-4frames.json).
