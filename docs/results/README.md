# Curated Simulation Results

This directory contains reproducible simulation outputs generated directly by **OS Resource Lab** (`oslab.lab.simulate`) across all five interactive labs, so reviewers can evaluate the project's outputs, traces, and policy comparisons directly on GitHub without running the application.

## Lab Result Documents

| Lab | Policies Evaluated | Key Demonstration | Results Document | Exported Artifacts |
| --- | --- | --- | --- | --- |
| CPU Scheduling | FCFS, SJF, SRTF, Round Robin, Priority, Preemptive Priority | Preemptive SRTF vs non-preemptive FCFS/SJF and Round Robin slice fairness | [cpu-scheduling.md](cpu-scheduling.md) | [Scenario JSON](exports/cpu-morning-queue.json) · [Comparison CSV](exports/cpu-comparison.csv) |
| Page Replacement | FIFO, LRU, Optimal | Belady's anomaly (FIFO faults rise from 9 to 10 at 3 -> 4 frames) and locality comparison | [page-replacement.md](page-replacement.md) | [3-frame JSON](exports/pages-belady-3frames.json) · [4-frame JSON](exports/pages-belady-4frames.json) · [Comparison CSV](exports/pages-belady-3frames-comparison.csv) |
| Banker's Algorithm | Banker's Safety & Request Evaluation | Safe sequence derivation, granted vs rejected unsafe request rollback, and unsafe initial state | [bankers-algorithm.md](bankers-algorithm.md) | [Safe Scenario JSON](exports/banker-safe-system.json) |
| Memory Allocation | First Fit, Best Fit, Worst Fit | Block splitting, adjacent-hole coalescing, and external fragmentation failures | [memory-allocation.md](memory-allocation.md) | [Scenario JSON](exports/allocation-fragmentation-trap.json) · [Comparison CSV](exports/allocation-fragmentation-comparison.csv) |
| Disk Scheduling | FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK | Seek-distance comparison, boundary reversals, and circular wrap cost | [disk-scheduling.md](disk-scheduling.md) | [Scenario JSON](exports/disk-across-platter.json) · [Comparison CSV](exports/disk-comparison.csv) |

## Legacy CLI Report

The repository root also preserves [example_report.html](../../example_report.html), which is a **legacy CLI-generated standalone HTML report** produced by `main.py --input samples/baseline.json` (`oslab/reporting.py`). It covers the historical CLI subset (CPU FCFS/SJF/Round Robin, Memory FIFO/LRU, Disk FCFS/SSTF/SCAN, and Banker's safety check) and does not include the additional GUI policies (SRTF, Priority variants, Optimal, C-SCAN, LOOK, C-LOOK, or Memory Allocation).

## Reproducing These Results Locally

1. Start the GUI (`.\.venv\Scripts\python.exe launch.py` on Windows or `bash start.sh` on Linux).
2. Open any lab and select the matching built-in preset, or click **Import JSON** and load any version-1 scenario file from [exports/](exports/).
3. Run the simulation and inspect the **Visualization**, **Execution trace**, and **Compare algorithms** tabs.
4. For the CLI baseline workload, run `py main.py --input samples/baseline.json` (Windows) or `python3 main.py --input samples/baseline.json` (Linux).
