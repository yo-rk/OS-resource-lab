# Banker's Algorithm — Simulation Results

![Banker's Algorithm Safe Sequence and Granted Request](../screenshots/bankers-algorithm.png)

## Workload 1: Safe System & Resource Request Evaluation

- **Scenario JSON (GUI v1):** [banker-safe-system.json](exports/banker-safe-system.json)
- **CLI Sample:** [samples/baseline.json](../../samples/baseline.json)
- **Initial Available Vector:** `[3, 3, 2]` (3 resource types: `R0, R1, R2`)

| Process | Allocation `[R0, R1, R2]` | Maximum `[R0, R1, R2]` | Need (`Max - Alloc`) |
| --- | --- | --- | --- |
| `P0` | `[0, 1, 0]` | `[7, 5, 3]` | `[7, 4, 3]` |
| `P1` | `[2, 0, 0]` | `[3, 2, 2]` | `[1, 2, 2]` |
| `P2` | `[3, 0, 2]` | `[9, 0, 2]` | `[6, 0, 0]` |
| `P3` | `[2, 1, 1]` | `[2, 2, 2]` | `[0, 1, 1]` |
| `P4` | `[0, 0, 2]` | `[4, 3, 3]` | `[4, 3, 1]` |

### Safety Check Result

- **Safe State:** `Yes`
- **Safe Sequence:** `P1 -> P3 -> P0 -> P2 -> P4`

| Step | Process | Need | Work Before | Released Allocation | Work After | Finished |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `P1` | `[1, 2, 2]` | `[3, 3, 2]` | `[2, 0, 0]` | `[5, 3, 2]` | `P1` |
| 2 | `P3` | `[0, 1, 1]` | `[5, 3, 2]` | `[2, 1, 1]` | `[7, 4, 3]` | `P1, P3` |
| 3 | `P0` | `[7, 4, 3]` | `[7, 4, 3]` | `[0, 1, 0]` | `[7, 5, 3]` | `P1, P3, P0` |
| 4 | `P2` | `[6, 0, 0]` | `[7, 5, 3]` | `[3, 0, 2]` | `[10, 5, 5]` | `P1, P3, P0, P2` |
| 5 | `P4` | `[4, 3, 1]` | `[10, 5, 5]` | `[0, 0, 2]` | `[10, 5, 7]` | `P1, P3, P0, P2, P4` |

### Resource Request Evaluations (from the Safe State)

| Request | Need & Availability Check | Safety Check on Tentative State | Decision | Resulting State |
| --- | --- | --- | --- | --- |
| **`P1` requests `[1, 0, 2]`** | `[1,0,2] <= Need[P1] ([1,2,2])` and `<= Available ([3,3,2])` | Safe (`P1 -> P3 -> P0 -> P2 -> P4`) | **Granted**: tentative allocation preserves a safe sequence. | `Available = [2, 3, 0]`, `Allocation[P1] = [3, 0, 2]`, `Need[P1] = [0, 2, 0]` |
| **`P4` requests `[3, 3, 0]`** | `[3,3,0] <= Need[P4] ([4,3,1])` and `<= Available ([3,3,2])` | **Unsafe** (tentative `Available = [0, 0, 2]` cannot satisfy any process's Need) | **Rejected**: tentative allocation is unsafe. Original state retained. | Original state retained (`Available = [3, 3, 2]`) |

---

## Workload 2: Initial Unsafe State (`samples/arrivals.json`)

- **Preset:** `No safe sequence` ([samples/arrivals.json](../../samples/arrivals.json))
- **Available Vector:** `[0, 0]`

| Process | Allocation | Maximum | Need |
| --- | --- | --- | --- |
| `P0` | `[1, 0]` | `[1, 1]` | `[0, 1]` |
| `P1` | `[0, 1]` | `[1, 1]` | `[1, 0]` |

- **Safe State:** `No`
- **Safe Sequence:** `None`
- **Unfinished Processes:** `P0, P1`
- **Trace Step 1 (`Blocked`):** `Work before = [0, 0]`, `Work after = [0, 0]`, Explanation: *"No unfinished process has Need <= Work. This state is unsafe; this alone does not prove an actual deadlock."*

## What These Results Demonstrate

- **Tentative allocation and rollback:** Banker's Algorithm does not reject `P4`'s `[3, 3, 0]` request because resources are unavailable today—`[3, 3, 0] <= [3, 3, 2]` is initially available—it rejects it because granting it would leave `[0, 0, 2]`, from which no process can guarantee completion.
- **Unsafe vs. deadlocked:** An unsafe state means completion cannot be guaranteed if all processes claim their full declared maxima; it does not by itself prove an active deadlock unless all processes are currently blocked requesting those resources.

## Reproduce Locally

1. Open **Banker's Algorithm** in the GUI (`A safe system`), click **Run simulation**, then evaluate `P1` requesting `1, 0, 2` (granted; click **Apply granted state** to commit) and reset inputs before evaluating `P4` requesting `3, 3, 0` (rejected).
2. Switch preset to **No safe sequence** and run to inspect the unsafe trace.
