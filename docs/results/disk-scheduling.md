# Disk Scheduling — Simulation Results

![Disk Scheduling SCAN Head Movement](../screenshots/disk-scheduling.png)

## Workload (`Across the platter`)

- **Scenario JSON (GUI v1):** [disk-across-platter.json](exports/disk-across-platter.json)
- **CLI Sample:** [samples/baseline.json](../../samples/baseline.json)
- **Parameters:** Initial head = `53`, Cylinders = `200` (`0..199`), Initial direction = `right` (increasing)
- **Request Queue:** `[98, 183, 37, 122, 14, 124, 65, 67]`

## Algorithm Comparison

Exported CSV: [disk-comparison.csv](exports/disk-comparison.csv)

| Algorithm | Total Head Movement (cylinders) | Average Movement per Request | Complete Head Path |
| --- | ---: | ---: | --- |
| **FCFS** | 640 | 80.000 | `53 -> 98 -> 183 -> 37 -> 122 -> 14 -> 124 -> 65 -> 67` |
| **SSTF** | **236** | **29.500** | `53 -> 65 -> 67 -> 37 -> 14 -> 98 -> 122 -> 124 -> 183` |
| **SCAN** | 331 | 41.375 | `53 -> 65 -> 67 -> 98 -> 122 -> 124 -> 183 -> 199 (boundary) -> 37 -> 14` |
| **C-SCAN** | 382 | 47.750 | `53 -> 65 -> 67 -> 98 -> 122 -> 124 -> 183 -> 199 (boundary) -> 0 (wrap) -> 14 -> 37` |
| **LOOK** | 299 | 37.375 | `53 -> 65 -> 67 -> 98 -> 122 -> 124 -> 183 -> 37 -> 14` |
| **C-LOOK** | 322 | 40.250 | `53 -> 65 -> 67 -> 98 -> 122 -> 124 -> 183 -> 14 (wrap) -> 14 -> 37` |

## Representative Step-by-Step Traces

### SCAN (Total: 331 cylinders)

| Step | From | To | Movement | Kind |
| ---: | ---: | ---: | ---: | --- |
| 1 | 53 | 65 | 12 | request |
| 2 | 65 | 67 | 2 | request |
| 3 | 67 | 98 | 31 | request |
| 4 | 98 | 122 | 24 | request |
| 5 | 122 | 124 | 2 | request |
| 6 | 124 | 183 | 59 | request |
| 7 | 183 | 199 | 16 | boundary |
| 8 | 199 | 37 | 162 | request |
| 9 | 37 | 14 | 23 | request |

### C-LOOK (Total: 322 cylinders)

| Step | From | To | Movement | Kind |
| ---: | ---: | ---: | ---: | --- |
| 1 | 53 | 65 | 12 | request |
| 2 | 65 | 67 | 2 | request |
| 3 | 67 | 98 | 31 | request |
| 4 | 98 | 122 | 24 | request |
| 5 | 122 | 124 | 2 | request |
| 6 | 124 | 183 | 59 | request |
| 7 | 183 | 14 | 169 | wrap |
| 8 | 14 | 14 | 0 | request |
| 9 | 14 | 37 | 23 | request |

## What These Results Demonstrate

- **Seek ordering vs FCFS:** Ordering requests geographically cuts head travel dramatically compared to FCFS (`640` cylinders down to `236` under SSTF and `299` under LOOK).
- **SCAN vs LOOK:** LOOK avoids unnecessary travel from the last upward request (`183`) to physical boundary `199` and back, saving `(199 - 183) * 2 = 32` cylinders (`331 -> 299`).
- **Circular wrap convention:** Both C-SCAN (`199 -> 0`, `199` cylinders) and C-LOOK (`183 -> 14`, `169` cylinders) include wrap-return travel in total head movement, making their totals transparent and reproducible (`382` and `322`).

## Reproduce Locally

1. Open **Disk Scheduling** in the GUI, keep preset **Across the platter**, run **SCAN** or **C-LOOK**, and open **Compare algorithms**.
2. Or import [disk-across-platter.json](exports/disk-across-platter.json).
