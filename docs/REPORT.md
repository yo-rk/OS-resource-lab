# OS Resource Lab — Academic Project Report

## 1. Problem Statement and Objectives

Operating system resource-management decisions—such as preemptive CPU scheduling, page replacement anomalies, deadlock avoidance, contiguous memory fitting, and disk head movement—are difficult to observe through static textbook definitions alone. **OS Resource Lab** makes these decisions inspectable through configurable workloads, deterministic step-by-step traces, interactive state visualizations, and identical-input policy comparisons.

**Objectives:**
- Implement textbook-faithful deterministic models across five core operating systems domains.
- Pair every simulation with immutable execution snapshots, step explanations, and visual timelines.
- Compare competing policies on identical workloads without confounding input changes.
- Support reproducible offline classroom demonstrations, portable JSON scenarios, CSV exports, and automated cross-platform verification.

---

## 2. Scope

The workbench covers **19 policies across five interactive labs**:
- **CPU Scheduling (6):** FCFS, non-preemptive SJF, SRTF, Round Robin, non-preemptive Priority, Preemptive Priority.
- **Page Replacement (3):** FIFO, LRU, Optimal.
- **Deadlock Avoidance (1):** Banker's Algorithm (safety check and tentative resource-request evaluation).
- **Contiguous Memory Allocation (3):** First Fit, Best Fit, Worst Fit (with block splitting and adjacent-hole coalescing).
- **Disk Scheduling (6):** FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK.

A preserved CLI and standalone HTML report engine (`main.py`, `run.sh`, `batch.sh`) remains available for multi-module batch execution across the historical 4-module subset. This is an educational simulator; it does not interact with or measure the host kernel.

---

## 3. System Architecture and Data Flow

```text
React + TypeScript (frontend/src/)
   │  POST /api/validate  |  POST /api/simulate
   ▼
FastAPI Service (backend/app.py) + static dist/ serving
   │
   ▼
Validated Simulation Service (oslab/lab.py & oslab/validation.py)
   ├──▶ oslab/cpu.py       (FCFS, SJF, Round Robin) + SRTF / Priority in lab.py
   ├──▶ oslab/memory.py    (FIFO, LRU) + Optimal in lab.py
   ├──▶ oslab/deadlock.py  (Banker's safety check) + request evaluation in lab.py
   ├──▶ oslab/lab.py       (First Fit, Best Fit, Worst Fit memory allocation)
   └──▶ oslab/disk.py      (FCFS, SSTF, SCAN) + C-SCAN, LOOK, C-LOOK in lab.py
```

### Module Responsibilities

| Component | Responsibility |
| --- | --- |
| `frontend/src/data.ts` | Module metadata, two built-in presets per lab, formulas, and concise policy descriptions |
| `frontend/src/Editors.tsx` | Structured editors for process tables, reference strings, Banker matrices/requests, holes/operations, and disk queues |
| `frontend/src/Visuals.tsx` | SVG Gantt timelines, frame snapshots, Banker Work/Need views, address maps, disk head plots, and result tables |
| `frontend/src/main.tsx` | Navigation, API requests, stale-result invalidation, playback timer, comparisons, CSV/JSON export, and `localStorage` |
| `frontend/src/style.css` | Responsive layout (sidebar collapses into a drawer below `700px`) |
| `backend/app.py` | FastAPI endpoints (`/api/health`, `/api/validate`, `/api/simulate`) and production static mount for `dist/` |
| `oslab/lab.py` | Shared GUI boundary validation and deterministic trace/comparison execution without input mutation |
| `oslab/validation.py` | Strict type, bound, uniqueness, matrix-dimension, and unknown-field checks (`InputError`) |
| `oslab/cpu.py`, `memory.py`, `disk.py`, `deadlock.py` | Core Python algorithm implementations reused by both GUI (`lab.py`) and CLI (`engine.py`) |
| `oslab/engine.py`, `reporting.py`, `main.py` | Legacy CLI/Bash workload runner and standalone HTML/CSV/JSON/text exporter |
| `launch.py` | Cross-platform production/dev launcher, `/api/health` readiness probe, and child process cleanup |

### REST API and JSON Schemas

- `GET /api/health` -> `{"status": "ok", "mode": "simulation"}`.
- `POST /api/validate` -> validates `{"module", "algorithm", "data"}` without running simulations (`extra='forbid'`).
- `POST /api/simulate` -> returns `algorithm`, `trace`, `metrics`, and identical-workload `comparison` metrics across all policies of the selected `module` (plus `processes` for CPU; `need`, `sequence`, `unfinished`, `state`, and optional `decision` for Banker). Validation failures return HTTP `422`.
- **GUI Scenario JSON vs. Legacy CLI Workload JSON:** GUI **Import JSON** / **Export JSON** uses single-lab version-1 envelopes (`{"version": 1, "name": "...", "module": "...", "algorithm": "...", "data": {...}}`, under `100 KB`). Legacy CLI files under `samples/` use multi-module objects (`name` plus any nonempty subset of `cpu`, `memory`, `disk`, `deadlock`, under `1 MB`) for `main.py`.

### Concurrency, Runtime, and Persistence

- **Stale-Response & Timer Safety:** Every input edit clears prior results, stops playback, and increments a generation counter; out-of-order responses with mismatched generation tokens are discarded. Playback is pure index stepping over immutable snapshots via a single managed React interval.
- **Deployment & Persistence Model:** Production serves both `/api` and compiled `dist/` assets from one local `127.0.0.1:8000` FastAPI process (no CORS required). Development runs Vite (`127.0.0.1:5173`) proxying `/api` to FastAPI (`8000`). Saved scenarios persist per browser origin in `localStorage` (up to `30` entries); JSON exports provide portability across machines. No credentials, `eval()`, external CDNs, or telemetry are used.

---

## 4. Algorithms, Conventions, Formulas, and Bounds

### 4.1 CPU Scheduling

- **Model:** Single CPU, integer ticks starting at `t = 0`, known burst lengths, no I/O blocking, zero context-switch overhead. Lower priority numbers represent higher priority. General ties break by arrival time, then original input order.
- **Policies:**
  - **FCFS:** Non-preemptive FIFO ready queue.
  - **SJF:** Non-preemptive smallest original burst among arrived processes.
  - **SRTF:** Preemptive shortest remaining burst, reconsidered every tick.
  - **Round Robin:** Up to one quantum per dispatch; new arrivals during or at a slice boundary enter the ready queue before the unfinished running process is requeued.
  - **Priority / Preemptive Priority:** Lowest priority number runs to completion (non-preemptive) or is reconsidered every tick (preemptive).
- **Trace & Idle Convention:** When no process is ready, the clock jumps to the next arrival and records an `IDLE` interval. Contiguous same-process ticks in preemptive policies merge for presentation. Ready-queue and process-state cards describe the **start** of the selected dispatch interval.
- **Formulas:**
  - $\text{Turnaround} = \text{Completion} - \text{Arrival}$
  - $\text{Waiting} = \text{Turnaround} - \text{Burst}$
  - $\text{Response} = \text{First CPU Start} - \text{Arrival}$
  - $\text{Utilization (\%)} = \frac{\sum \text{Burst}}{\text{Final Completion Time}} \times 100$ (includes initial idle time from `t = 0`)
  - $\text{Throughput} = \frac{\text{Process Count}}{\text{Final Completion Time}}$
- **GUI Limits:** `1–30` processes; arrival `0–1,000`; burst `1–500`; priority `0–100`; quantum `1–1,000`; total burst `<= 2,000` ticks; unique printable IDs (`1–20` chars, excluding `IDLE`).

### 4.2 Page Replacement

- **Model:** Demand paging with initially empty, fixed physical frame slots. Empty slots fill before eviction.
- **Policies:** **FIFO** evicts the earliest-loaded page (hits do not change load order). **LRU** evicts the least-recently-used page (hits update recency). **Optimal** evicts the resident page with the farthest future reference (`infinity` if never referenced again, breaking ties by frame slot order); it serves as a theoretical offline lower bound.
- **Formulas:** $\text{Hits} + \text{Faults} = \text{Reference Count}$; $\text{Hit Ratio} = \frac{\text{Hits}}{\text{References}}$; $\text{Fault Ratio} = \frac{\text{Faults}}{\text{References}}$.
- **Belady's Anomaly:** On `[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]`, FIFO faults increase from `9` (3 frames) to `10` (4 frames), whereas stack algorithms LRU (`10 -> 8`) and Optimal (`7 -> 6`) do not regress.
- **GUI Limits:** `1–12` frames; `1–100` references; page IDs `0–999`.

### 4.3 Banker's Algorithm

- **Model:** $\text{Need} = \text{Maximum} - \text{Allocation}$. Starting with `Work = Available` and all processes unfinished, the safety check repeatedly picks the first unfinished process in input order whose $\text{Need} \le \text{Work}$ component-wise, releases its allocation (`Work = Work + Allocation`), and records the step.
- **Request Evaluation:** A request must be non-negative, $\le \text{Need}[i]$, and $\le \text{Available}$. It is applied to a deep copy and accepted only if the tentative state passes the safety check; otherwise the original state is retained unchanged. Granted states require an explicit **Apply granted state** click to update the editor.
- **Interpretation:** An unsafe state indicates completion cannot be guaranteed under declared maximum claims; it does not by itself prove an active deadlock.
- **GUI Limits:** `1–12` processes; `1–6` resource types; values `0–1,000`; `Allocation <= Maximum` component-wise.

### 4.4 Contiguous Memory Allocation

- **Model:** Variable-size free holes with explicit `[start, start + size)` intervals (table displays inclusive end `start + size - 1`). Gaps between initial holes represent unavailable memory. Adjacent free holes coalesce at initialization and upon every `free`. No compaction is performed.
- **Policies:** **First Fit** picks the first adequate hole by address; **Best Fit** picks the smallest adequate hole; **Worst Fit** picks the largest adequate hole (size ties break by lowest address). Duplicate active IDs, unknown frees, and no-fit allocations are logged as failed operations without altering memory.
- **Formulas:** $\text{Total Free} = \sum \text{Free Hole Sizes}$; $\text{External Fragmentation Indicator} = 1 - \frac{\text{Largest Hole}}{\text{Total Free}}$ (`0` when `Total Free = 0`). Total managed bytes remain conserved across all steps.
- **GUI Limits:** `1–20` non-overlapping initial holes; `1–100` operations; addresses `0–100,000`; positive sizes `<= 100,000`.

### 4.5 Disk Scheduling

- **Model:** Static request queue on cylinders `0..cylinders - 1`. Requests at the starting head are served first by sweep policies; duplicate requests remain separate steps. Every movement—including boundary reversals and circular wraps—counts toward total movement; all policies stop once all requests are served.
- **Policies:** **FCFS** (queue order); **SSTF** (nearest cylinder, ties by input order); **SCAN** (sweeps in `direction`, touches physical boundary `0` or `cylinders - 1` only if opposite-side requests remain, then reverses); **LOOK** (reverses at last pending request in current direction); **C-SCAN** (sweeps to boundary, wraps to opposite boundary, continues in same direction); **C-LOOK** (jumps from outermost request to farthest opposite request, continues in same direction).
- **Formulas:** $\text{Total Movement} = \sum |\text{next} - \text{current}|$; $\text{Average Movement} = \frac{\text{Total Movement}}{\text{Request Count}}$.
- **GUI Limits:** `1–100` requests; `1–10,000` cylinders; head and requests within `0..cylinders - 1`.

---

## 5. Complexity Analysis

Let $n$ be process/allocation count, $T$ total CPU time ticks, $r$ page references, $f$ frame count, $m$ Banker resource types, $b$ memory blocks, and $d$ disk requests:

| Module / Policy | Time Complexity | Extra Space (excl. trace text) |
| --- | --- | --- |
| CPU (FCFS / Round Robin) | $O(n \log n + \text{slices})$ | $O(n)$ |
| CPU (SJF / Priority non-preemptive) | $O(n^2)$ | $O(n)$ |
| CPU (SRTF / Preemptive Priority) | $O(T n)$ | $O(n)$ |
| Paging (FIFO / LRU) | $O(r f)$ | $O(r f)$ (frame snapshots) |
| Paging (Optimal) | $O(r^2 f)$ | $O(r f)$ |
| Banker's Safety Check | $O(n^2 m)$ | $O(n m)$ |
| Contiguous Memory Allocation | $O(\text{ops} \cdot b)$ | $O(\text{ops} \cdot b)$ (snapshots) |
| Disk (FCFS / SSTF) | $O(d)$ / $O(d^2)$ | $O(d)$ |
| Disk (SCAN / C-SCAN / LOOK / C-LOOK) | $O(d \log d)$ | $O(d)$ |

These bounded educational implementations prioritize transparent step-by-step traces over large-scale kernel-level optimization.

---

## 6. Validation, Results, and Limitations

- **Verification:** Covered by `59` automated Python unit, property-based conservation, oracle-comparison (`LRU` backward-history and exhaustive-permutation `Banker`), validation, API, HTML-escaping, and CLI integration tests (`tests/test_simulator.py`, `tests/test_lab.py`), plus TypeScript/Vite build checks and cross-platform GitHub Actions CI (`ubuntu-latest` and `windows-latest`). Full execution logs and boundaries are recorded in [VERIFICATION.md](VERIFICATION.md).
- **Curated Results:** Representative inputs, comparison tables, and exported artifacts for all five labs are published under [docs/results/README.md](results/README.md).
- **Limitations & Future Work:** No context-switch overhead, I/O blocking, multiprocessor scheduling, memory compaction, rotational disk latency, live OS telemetry, or multi-user backend persistence. Future extensions could add aging for priority scheduling, I/O-coupled process states, TLB/multi-level paging, and shareable URL-encoded scenarios.
