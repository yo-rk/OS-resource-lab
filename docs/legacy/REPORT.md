> **Historical Notice:** This report documents the original command-line/HTML-report capstone release (4 modules, 9 algorithms, and 33 unit tests). The current interactive GUI application (`launch.py`, `backend/app.py`, `oslab/lab.py`, and `frontend/`) expands the system to **5 interactive labs, 19 policies, and 59 automated tests**. See [README.md](../../README.md), [docs/REPORT.md](../REPORT.md), and [docs/VERIFICATION.md](../VERIFICATION.md) for current details.

# OS Resource Lab — Capstone Report

## Objective

Build an integrated Python-and-Bash application that simulates major operating-system resource-management functions and produces reproducible analytical results. The submitted application supports CPU scheduling, page replacement, HDD scheduling and a Banker's safety check.

## Design and workflow

A user chooses a sample or supplies a JSON workload through the common menu or command line. The loader checks file size and parses JSON. Central validation checks types, ranges, duplicate process identifiers and matrix consistency. The engine dispatches each selected module. All algorithms return the same outer result structure containing a module name, algorithm name, metrics and execution trace. One exporter produces HTML, CSV, JSON and text evidence.

The sequence is load, validate, simulate, calculate metrics, export and log. Bash provides a launcher and a batch workflow that runs the test suite before executing the sample datasets.

| Layer | Implementation | Data structures |
| --- | --- | --- |
| User interaction | `main.py` | Argument namespace, JSON dictionaries |
| Validation | `oslab/validation.py` | Sets for identifiers, lists and matrices |
| Orchestration | `oslab/engine.py` | Shared result list |
| CPU | `oslab/cpu.py` | Sorted arrivals, deque ready queue, remaining-time dictionaries |
| Memory | `oslab/memory.py` | Fixed frame list, load-time and last-use dictionaries |
| Disk | `oslab/disk.py` | Pending requests, sorted directional lists, movement trace |
| Deadlock | `oslab/deadlock.py` | Available/work vectors, allocation/maximum/need matrices |
| Analysis and export | `oslab/reporting.py` | Metric tables, trace rows, embedded HTML/SVG charts |

The modules share configuration, execution flow, errors, logging and reporting. Each module's workload describes a separate experiment. Coupling CPU scheduling to memory faults and I/O would require an event-driven process model, which is outside this implementation's scope.

## Algorithms and assumptions

### CPU scheduling

FCFS executes ready processes in arrival order. Non-preemptive SJF selects the smallest burst among currently ready processes and runs it to completion. Round Robin gives each ready process at most one quantum before requeueing it if unfinished.

Arrival ties use input order. SJF burst ties use arrival and then input order. Round Robin admits arrivals at the slice-ending instant before requeueing the interrupted process. Idle intervals are explicitly recorded. Burst lengths are known inputs. Context switches take zero time, and processes have no I/O-blocked state.

For process i, arrival A, burst B, first start S and completion C:

- Turnaround = C − A.
- Waiting = turnaround − B.
- Response = S − A.
- Average values = sum of process values / process count.
- CPU utilization = total burst time / final completion time × 100.
- Throughput = process count / final completion time.

The observation interval begins at time 0. These equations therefore include initial and intermediate CPU idle time. Waiting = turnaround − burst is valid for this model because no I/O waiting or switch overhead is simulated.

### Page replacement

Memory begins empty. Each reference is a hit if its page is resident and otherwise a fault. An empty frame is filled before replacement is considered. FIFO evicts the earliest-loaded resident page, and hits do not change FIFO order. LRU evicts the resident page whose last use is oldest, and hits update recency. Frame slots remain fixed in the displayed trace.

Hits + faults = number of references. Hit ratio = hits / number of references. Fault-service duration and dirty-page writeback are outside this model.

### Disk scheduling

FCFS follows input order. SSTF repeatedly chooses the nearest outstanding request, breaking equal-distance ties by original input order. SCAN serves the current direction, reaches the physical end cylinder if reversal is required, reverses, and stops after the final outstanding request. Requests already at the head are served with zero movement. Repeated requests remain separate requests.

Movement for a step = absolute difference between destination and previous position. Total movement = sum of step movements. Average movement = total movement / request count, including any SCAN boundary travel in the total. Boundary visits are labelled separately from serviced requests.

This is a static HDD model. Cylinder movement is a proxy for seek effort. Rotational delay, transfer duration, request arrival times and SSD behavior are outside the model.

### Banker's safety check

Need = maximum − allocation. Work begins as the available vector. Select the first unfinished process in input order whose need is component-wise no greater than work. Simulate completion by returning its existing allocation to work, and repeat. Completion of every process establishes a safe state and provides one safe sequence.

If the algorithm stalls, the state is unsafe under declared maximum claims. This does not establish that the system is currently deadlocked because outstanding actual requests are not supplied. The implementation checks snapshots and does not implement the separate resource-request granting algorithm.

## Baseline results

All algorithms within a module use identical inputs from `samples/baseline.json`.

| CPU algorithm | Average waiting | Average turnaround | Average response |
| --- | ---: | ---: | ---: |
| FCFS | 4.000 | 6.667 | 4.000 |
| SJF | 1.333 | 4.000 | 1.333 |
| Round Robin, quantum 2 | 3.000 | 5.667 | 2.000 |

A, B and C arrive at 0 and require 5, 2 and 1 time units. SJF serves C, B, A and reduces average waiting by moving short jobs ahead of the long job. Every policy completes at time 8, with 100% utilization and throughput of 0.375 processes per time unit. Equal throughput follows from the fixed total work and zero switch cost.

| Page algorithm, 3 frames | Faults | Hits | Hit ratio |
| --- | ---: | ---: | ---: |
| FIFO | 10 | 3 | 0.231 |
| LRU | 9 | 4 | 0.308 |

LRU has one fewer fault on this reference string. This single workload does not establish a universal ranking. The separate Belady test verifies that FIFO can produce more faults with more frames: the test string produces 9 faults with 3 frames and 10 with 4 frames.

| Disk algorithm | Total movement | Average movement |
| --- | ---: | ---: |
| FCFS | 640 | 80.000 |
| SSTF | 236 | 29.500 |
| SCAN, initially right | 331 | 41.375 |

SSTF avoids some of FCFS's long jumps. SCAN's total includes travel to cylinder 199 before reversal. These measurements describe movement on the finite sample queue, and do not evaluate starvation under continuously arriving requests.

The Banker baseline is safe. The implementation finds P1 → P3 → P0 → P2 → P4, finishing with work [10, 5, 7]. Multiple safe sequences may exist.

## Additional experiments

`samples/arrivals.json` introduces CPU idle gaps and later arrivals. All three algorithms have average waiting of 1.000. Round Robin reduces average response from 1.000 to 0.333 on this workload. Utilization is 53.846%. Its Banker snapshot is unsafe.

`samples/boundary.json` checks one process, one memory frame, repeated requests at the head and a one-cylinder disk. All disk policies correctly report zero movement. `samples/belady.json` supplies the four-frame reference string for FIFO/LRU analysis. The automated test compares the same string at three and four frames.

## Complexity

Let n be process count, k be Round Robin slices, r be page-reference count, f be frame count, d be disk-request count, and m be resource-type count. These bounds describe the implemented data structures.

| Algorithm | Time | Extra storage excluding report text |
| --- | --- | --- |
| FCFS | O(n log n), including arrival sort | O(n) |
| SJF | O(n²), including repeated ready scans | O(n) |
| Round Robin | O(n log n + k) | O(n + k), including trace |
| FIFO and LRU | O(rf), using frame scans | O(rf), including frame snapshots |
| Disk FCFS | O(d) | O(d) |
| SSTF | O(d²) | O(d) |
| SCAN | O(d log d) | O(d) |
| Banker safety | O(n²m) | O(nm), including trace |

The report emphasizes algorithmic metrics. No claims about implementation wall-clock benchmarking are made.

## Testing and reliability

The captured verification run passed 33 automated tests. They cover textbook-sized expected outputs, zero-distance disk requests, CPU idle time, slice-boundary arrivals, FIFO hits, LRU recency, Belady's anomaly, safe and unsafe allocations, input rejection, HTML escaping, export preservation and the CLI/menu entry points.

Randomized tests use fixed seeds. CPU tests check execution-time conservation and metric identities over 80 workloads per policy. LRU is compared with a backward-history oracle on 100 workloads. Banker safety is compared with exhaustive process permutations on 70 small snapshots. Disk tests check that every request is served exactly once on 50 workloads per policy.

Bash syntax checks and `batch.sh` execution also passed. See `evidence/test_results.txt` and `evidence/batch_run.txt`. Browser screenshot capture was blocked by the available environment. The generated `example_report.html` is included, and `evidence/SCREENSHOTS_TO_CAPTURE.md` lists the screenshots to capture locally. Visual browser rendering has not been verified here. The project was executed on Linux with Python 3.12. Windows operation remains to be confirmed on the student's computer.

Input validation prevents impossible values and bounds report size. Errors return a readable message and are logged. Batch execution stops on failure. Each output run receives a unique directory, and `COMPLETE` identifies a fully exported run. Partial export folders may remain after an operating-system write failure.

## Requirement mapping

| Assignment phase | Evidence in this project |
| --- | --- |
| System design and planning | Workflow, architecture, data structures and assumptions in this report |
| Core resource-management modules | Four implemented modules, common engine/menu and two Bash scripts |
| Analysis and comparison | Common per-module inputs, metrics, timelines, charts and observations |
| Testing and reliability | Automated tests, boundary/invalid inputs, logs and captured results |
| Documentation and demonstration | README, source, samples, traces, report and viva walkthrough; local screenshots pending |

## Development and interpretation

The implementation was produced with AI coding assistance and checked through automated and manual-output review. The student should reproduce the demonstration and be able to explain the assumptions, calculations and source functions. Future work could add resource-request handling to Banker, preemptive SJF, measured switch cost and a shared event-driven CPU/memory/I/O simulation.
