# CPU Scheduling — Simulation Results

![CPU Scheduling SRTF Visualization](../screenshots/cpu-scheduling.jpg)

## Workload (`The morning queue`)

- **Scenario JSON (GUI v1):** [cpu-morning-queue.json](exports/cpu-morning-queue.json)
- **CLI Baseline Equivalent:** [samples/baseline.json](../../samples/baseline.json) (uses `A`, `B`, `C` at arrival `0` for the legacy 3-policy CLI engine)
- **Time Quantum (Round Robin):** `2`
- **Priority Convention:** Lower integer = higher priority; ties break by arrival time, then input order.

| Process | Arrival | Burst | Priority |
| --- | ---: | ---: | ---: |
| `P1` | 0 | 7 | 3 |
| `P2` | 2 | 4 | 1 |
| `P3` | 4 | 1 | 2 |
| `P4` | 5 | 4 | 2 |

## Algorithm Comparison

![CPU Scheduling Algorithm Comparison](../screenshots/cpu-comparison.png)

Exported CSV: [cpu-comparison.csv](exports/cpu-comparison.csv)

| Algorithm | Avg Waiting | Avg Turnaround | Avg Response | Utilization (%) | Throughput (proc/tick) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **FCFS** | 4.75 | 8.75 | 4.75 | 100.00 | 0.25 |
| **SJF** (non-preemptive) | 4.00 | 8.00 | 4.00 | 100.00 | 0.25 |
| **SRTF** (preemptive) | **3.00** | **7.00** | **0.50** | 100.00 | 0.25 |
| **Round Robin** (`q=2`) | 5.00 | 9.00 | 1.50 | 100.00 | 0.25 |
| **Priority** (non-preemptive) | 4.75 | 8.75 | 4.75 | 100.00 | 0.25 |
| **Preemptive Priority** | 3.25 | 7.25 | 1.00 | 100.00 | 0.25 |

## Execution Timelines

| Algorithm | Dispatch Intervals |
| --- | --- |
| **FCFS** | `P1[0–7)` -> `P2[7–11)` -> `P3[11–12)` -> `P4[12–16)` |
| **SJF** | `P1[0–7)` -> `P3[7–8)` -> `P2[8–12)` -> `P4[12–16)` |
| **SRTF** | `P1[0–2)` -> `P2[2–4)` -> `P3[4–5)` -> `P2[5–7)` -> `P4[7–11)` -> `P1[11–16)` |
| **Round Robin (`q=2`)** | `P1[0–2)` -> `P2[2–4)` -> `P1[4–6)` -> `P3[6–7)` -> `P2[7–9)` -> `P4[9–11)` -> `P1[11–13)` -> `P4[13–15)` -> `P1[15–16)` |
| **Priority** | `P1[0–7)` -> `P2[7–11)` -> `P3[11–12)` -> `P4[12–16)` |
| **Preemptive Priority** | `P1[0–2)` -> `P2[2–6)` -> `P3[6–7)` -> `P4[7–11)` -> `P1[11–16)` |

## Per-Process Metrics (SRTF Trace)

| Process | Arrival | Burst | Priority | Completion | Turnaround | Waiting | Response |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `P1` | 0 | 7 | 3 | 16 | 16 | 9 | 0 |
| `P2` | 2 | 4 | 1 | 7 | 5 | 1 | 0 |
| `P3` | 4 | 1 | 2 | 5 | 1 | 0 | 0 |
| `P4` | 5 | 4 | 2 | 11 | 6 | 2 | 2 |

### SRTF Step-by-Step Dispatch Trace

| Step | Interval | Running | Ready Queue at Dispatch | Explanation |
| ---: | --- | --- | --- | --- |
| 1 | `[0, 2)` | `P1` | `—` | At `t=0`, `P1` runs under SRTF. |
| 2 | `[2, 4)` | `P2` | `P1` | At `t=2`, `P2` (burst 4) preempts `P1` (remaining 5). |
| 3 | `[4, 5)` | `P3` | `P2, P1` | At `t=4`, `P3` (burst 1) preempts `P2` (remaining 2). |
| 4 | `[5, 7)` | `P2` | `P4, P1` | At `t=5`, `P2` (remaining 2) resumes ahead of `P4` (4) and `P1` (5). |
| 5 | `[7, 11)` | `P4` | `P1` | At `t=7`, `P4` (remaining 4) runs ahead of `P1` (5). |
| 6 | `[11, 16)` | `P1` | `—` | At `t=11`, `P1` completes its remaining 5 ticks. |

## What These Results Demonstrate

- **Preemption vs non-preemption:** Because `P1` arrives first with burst `7`, all non-preemptive policies (FCFS, SJF, Priority) must wait until `t=7` before dispatching shorter or higher-priority arrivals. SRTF and Preemptive Priority cut average waiting time from `4.75` to `3.00` and `3.25`, and average response time to `0.50` and `1.00`.
- **Responsiveness vs waiting time:** Round Robin keeps average response low (`1.50`) by giving new arrivals early CPU slices, even though extra preemptions increase average waiting (`5.00`) under zero context-switch cost.
- **Identical throughput:** Because total work (`16` ticks) is identical and there is no idle gap or switching overhead, all six policies finish at `t=16` (`100%` utilization, `0.25` processes/tick).

## Reproduce Locally

1. Open the GUI, click **CPU Scheduling**, keep preset **The morning queue**, choose **SRTF**, and click **Run simulation**.
2. Or click **Import JSON** and load [cpu-morning-queue.json](exports/cpu-morning-queue.json).
