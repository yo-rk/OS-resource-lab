# Understand and defend your project

## Start with a demonstration

Open `example_report.html`. Run `py main.py` on Windows or `bash run.sh` on Ubuntu. Choose 1 and open the newly printed report path. Compare it with the bundled example.

Your project description can be:

> OS Resource Lab is an integrated Python-and-Bash simulator for CPU scheduling, page replacement, disk scheduling and Banker's safety checking. It accepts a shared JSON workload file, runs selected algorithms, and exports comparable metrics and step-by-step traces. Bash automates testing and sample execution.

## Read the code in this order

1. `samples/baseline.json` describes everything the program is given.
2. `main.py` loads it, handles errors and provides the menu.
3. `oslab/engine.py` validates the workload and calls each module.
4. `oslab/cpu.py`, `memory.py`, `disk.py` and `deadlock.py` implement the decisions.
5. `oslab/reporting.py` turns calculated results into tables and charts.
6. `tests/test_simulator.py` explains how those calculations are checked.

You should be able to find the function responsible for an output and explain its inputs, state changes and returned result.

## CPU example you can calculate

A, B and C arrive at time 0. Their bursts are 5, 2 and 1.

| Algorithm | Execution intervals | Waiting times in A, B, C order |
| --- | --- | --- |
| FCFS | A 0–5, B 5–7, C 7–8 | 0, 5, 7 |
| SJF | C 0–1, B 1–3, A 3–8 | 3, 1, 0 |
| Round Robin, q=2 | A 0–2, B 2–4, C 4–5, A 5–7, A 7–8 | 3, 2, 4 |

For A in Round Robin, completion is 8, arrival is 0 and burst is 5. Turnaround is 8, waiting is 3 and response is 0. The two adjacent A intervals remain separate because each is a scheduler time slice, even though no other process is ready.

In `cpu.py`, `pending` holds arrivals sorted by arrival time and original order. `ready` holds eligible processes. `remaining` tracks unfinished CPU work. `first_start` records the first run only. `completion` records when remaining work reaches zero.

Change quantum to 10 and run again. Every burst fits in one slice, so Round Robin agrees with FCFS for this sample. Change B's arrival to 2 and check the documented boundary behavior.

## Memory example you can calculate

Use two frames and references [1, 2, 1, 3].

- Load 1, then 2. Both cause faults.
- Reference 1 again. It is a hit.
- Request 3. FIFO evicts 1 because it was loaded first. LRU evicts 2 because 1 was used more recently.

`loaded_at` records insertion time. `used_at` records latest use. A hit updates only `used_at`. The trace saves `frames.copy()` so earlier rows remain historical snapshots.

FIFO is simple, but it can discard a frequently used old page. LRU uses recency as a prediction of future use, and requires recency bookkeeping.

## Disk example you can calculate

Set head=50, requests=[10, 90], cylinders=100 and direction=left.

SCAN follows 50 → 10 → 0 → 90. Movement is 40 + 10 + 90 = 140. The visit to 0 is the physical-boundary step. A LOOK policy would reverse at the last request instead, producing a different total.

`visit()` records movement and updates the simulated head. SSTF chooses the smallest absolute distance. SCAN creates sorted left and right request lists and adds a boundary visit when reversal is necessary.

A cylinder number locates a request in the simplified HDD model. The movement metric is not measured milliseconds. Disk rotation and transfer time are not included.

## Banker example you can calculate

For the baseline, available is [3, 3, 2]. P1 has allocation [2, 0, 0] and maximum [3, 2, 2], so need is [1, 2, 2]. It can finish because every component of need fits available.

After simulated completion, work becomes [5, 3, 2]. The algorithm adds P1's original allocation back. The temporary resources granted to finish P1 are borrowed and returned within the completion step, so their net effect cancels.

For an unsafe example, let available=[0,0], allocations=[[1,0],[0,1]] and maximum=[[1,1],[1,1]]. Both processes need a resource currently unavailable, and the safety check cannot start a completion sequence.

An unsafe state lacks a guaranteed safe completion sequence under maximum claims. Diagnosing an existing deadlock requires actual outstanding requests. This application implements the safety check.

## Likely viva questions

| Question | Answer to understand |
| --- | --- |
| How is the application integrated? | One menu/CLI, workload format, validator, engine, logger and exporter serve all modules. |
| Why Python and Bash? | Python expresses algorithm state and calculates metrics. Bash launches the program and automates tests and dataset runs. |
| Why compare identical inputs? | Changing the workload and algorithm simultaneously confounds the comparison. |
| Why can SJF lower average waiting? | Short jobs can finish before a long job holds up the queue. The benefit depends on which jobs are ready. |
| Is your SJF preemptive? | No. A chosen process runs its full burst. |
| What does quantum change? | It limits each Round Robin turn. Small values produce more slices. This model assigns zero switch cost. |
| Are waiting and response the same? | They coincide for these non-preemptive CPU policies. Under Round Robin, a process may wait again after its first response. |
| Can FIFO get worse with more frames? | Yes. The test suite includes Belady's anomaly with 9 faults at three frames and 10 at four. |
| Is SSTF always the best? | It lowers movement on the baseline. A continual flow of nearby requests can delay distant requests, which the finite static model does not measure. |
| Why do two SCAN programs sometimes disagree? | Initial direction, cylinder bounds, boundary travel and stopping conventions can differ. Our conventions are explicit. |
| Why can multiple Banker sequences be correct? | Several processes can satisfy need <= work at the same point. We choose the first feasible process in input order. |
| Does this control real laptop resources? | It calculates a simplified simulation from supplied workloads. |
| How was correctness checked? | Known outputs, boundary tests, conserved CPU burst time, request conservation, and independent LRU/Banker oracles. |
| What are its limitations? | Known CPU bursts, zero switch cost, independent modules, static disk queues and Banker snapshot checking. |

## Five-minute demo route

1. Run the baseline and show the module menu and generated report.
2. Explain A's Round Robin turnaround and waiting calculations.
3. Open a memory trace and point to one hit and one eviction.
4. Show a SCAN boundary step and its contribution to movement.
5. Show the safe Banker sequence, then run `samples/arrivals.json` to show an unsafe snapshot.
6. Run the tests or show their captured output and the Bash batch script.

Before presenting, try explaining each of these without reading the answers. Revisit the corresponding source file whenever an explanation is unclear.
