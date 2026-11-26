# Memory Allocation — Simulation Results

![Memory Allocation Address Map and Coalescing](../screenshots/memory-allocation.png)

## Workload 1: `Split, free, repeat` (Coalescing Demonstration)

- **Initial Free Holes:** `[0..499]` (size `500`), `[700..999]` (size `300`) — note `[500..699]` is an unavailable gap; total managed free memory starts at `800` units.
- **Operations:** `1. Allocate A (200)` -> `2. Allocate B (100)` -> `3. Free A` -> `4. Allocate C (250)` -> `5. Free B`

### Final Policy Comparison

| Algorithm | Total Free | Largest Hole | External Fragmentation Indicator | Failed Operations | Final Memory Map |
| --- | ---: | ---: | ---: | ---: | --- |
| **First Fit** | 550 | 500 | `0.09` (`9.1%`) | 0 | `[0..499: Free (500)]`, `[700..949: C (250)]`, `[950..999: Free (50)]` |
| **Best Fit** | 550 | 300 | `0.45` (`45.5%`) | 0 | `[0..249: C (250)]`, `[250..499: Free (250)]`, `[700..999: Free (300)]` |
| **Worst Fit** | 550 | 500 | `0.09` (`9.1%`) | 0 | `[0..499: Free (500)]`, `[700..949: C (250)]`, `[950..999: Free (50)]` |

### First Fit Step-by-Step Trace

| Step | Operation | Status | Total Free | Largest Hole | Fragmentation | Memory Blocks After Operation |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 1 | `allocate A (200)` | OK | 600 | 300 | 50.0% | `A[0..199]`, `Free[200..499]`, `Free[700..999]` |
| 2 | `allocate B (100)` | OK | 500 | 300 | 40.0% | `A[0..199]`, `B[200..299]`, `Free[300..499]`, `Free[700..999]` |
| 3 | `free A` | OK | 700 | 300 | 57.1% | `Free[0..199]`, `B[200..299]`, `Free[300..499]`, `Free[700..999]` |
| 4 | `allocate C (250)` | OK | 450 | 200 | 55.6% | `Free[0..199]`, `B[200..299]`, `Free[300..499]`, `C[700..949]`, `Free[950..999]` |
| 5 | `free B` | OK | 550 | 500 | 9.1% | `Free[0..499]` (coalesced), `C[700..949]`, `Free[950..999]` |

---

## Workload 2: `Fragmentation trap`

- **Scenario JSON (GUI v1):** [allocation-fragmentation-trap.json](exports/allocation-fragmentation-trap.json)
- **Comparison CSV:** [allocation-fragmentation-comparison.csv](exports/allocation-fragmentation-comparison.csv)
- **Initial Free Holes:** `[0..99]` (size `100`), `[200..449]` (size `250`), `[600..749]` (size `150`) — total `500` units.
- **Operations:** `1. Allocate A (120)` -> `2. Allocate B (200)` -> `3. Free A` -> `4. Allocate C (300)`

### Policy Comparison

| Algorithm | Total Free | Largest Hole | External Fragmentation Indicator | Failed Operations | Outcome Summary |
| --- | ---: | ---: | ---: | ---: | --- |
| **First Fit** | 500 | 250 | `0.50` (`50.0%`) | **2** | `A(120)` takes `[200..319]`, so `B(200)` fails (`max hole=150`) and `C(300)` fails |
| **Best Fit** | 300 | 150 | `0.50` (`50.0%`) | **1** | `A(120)` fits `[600..719]` (150 hole), keeping `[200..449]` free so `B(200)` succeeds; `C(300)` fails |
| **Worst Fit** | 500 | 250 | `0.50` (`50.0%`) | **2** | `A(120)` takes largest hole `[200..449]`, leaving `B(200)` and `C(300)` without a fit |

## What These Results Demonstrate

- **Adjacent-hole coalescing:** In Step 5 of *Split, free, repeat* under First Fit, freeing `B` merges `Free[0..199]`, `B[200..299]`, and `Free[300..499]` into one contiguous `500`-unit hole, dropping external fragmentation from `55.6%` to `9.1%`.
- **Policy sensitivity:** In *Fragmentation trap*, Best Fit preserves the `250`-unit hole for `B(200)` by placing `A(120)` into the tighter `150`-unit hole, whereas First Fit and Worst Fit consume the `250`-unit hole first and fail on `B`.
- **Contiguous requirement:** Even with `500` total free units (`100 + 250 + 150`), `C(300)` fails across all policies because no single contiguous hole is `>= 300` units and compaction is not performed.

## Reproduce Locally

1. Open **Memory Allocation** in the GUI and run both **Split, free, repeat** and **Fragmentation trap** across **First Fit**, **Best Fit**, and **Worst Fit**.
2. Or import [allocation-fragmentation-trap.json](exports/allocation-fragmentation-trap.json).
