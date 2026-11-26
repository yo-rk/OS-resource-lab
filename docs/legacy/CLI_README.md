> **Historical Notice:** This document describes the preserved legacy CLI and Bash workflow (`main.py`, `run.sh`, `batch.sh`). For the main interactive React + FastAPI GUI workbench (5 labs, 19 policies, 59 automated tests), see the root [README.md](../../README.md).

# OS Resource Lab

An integrated Python-and-Bash capstone for comparing CPU scheduling, page replacement, HDD scheduling and Banker's safety checking.

## Open the included example first

Double-click `example_report.html` to view a completed baseline run in a browser. It contains comparison charts, CPU timelines, disk paths and expandable execution traces. All assets are embedded and work offline.

## Run on Windows

Install Python 3.10 or newer if Python is unavailable. Extract the ZIP, open a terminal in the `os_resource_lab` folder and run:

```powershell
py main.py
```

Select `1` to compare every module. The terminal prints the exact path of the generated `report.html`. Open that file in your browser.

To run a sample directly:

```powershell
py main.py --input samples/baseline.json
```

If your Python command is `python`, replace `py` with `python`.

## Run on Ubuntu, WSL or another Bash environment

Python 3.10+ and Bash are the only requirements. There are no pip dependencies.

```bash
bash run.sh
bash run.sh --input samples/baseline.json
bash batch.sh
```

`run.sh` launches the common Python application. `batch.sh` first executes the test suite and then runs all four sample workloads, stopping on the first failure. Both scripts work when called using an absolute path from another directory. `PYTHON_BIN` can override `python3`, for example `PYTHON_BIN=python bash batch.sh` in Git Bash.

The Bash component should be demonstrated in Ubuntu, WSL or Git Bash. Windows PowerShell can run the Python application directly.

## Custom inputs

Copy a JSON file from `samples`, edit its values, and run:

```bash
python3 main.py --input my_workload.json --module all --output outputs
```

The menu's option `6` also loads a JSON file. Invalid input leaves the previous valid workload selected. Files can contain any nonempty subset of `cpu`, `memory`, `disk` and `deadlock`. Each included section must be valid, even when running a single selected module.

| Section | Fields |
| --- | --- |
| CPU | `processes` containing unique string `id`, integer `arrival` and positive integer `burst`; positive `quantum` |
| Memory | Nonempty integer `references`; positive `frames` |
| Disk | Nonempty integer `requests`; `head`; positive `cylinders`; `direction` set to `left` or `right` |
| Deadlock | Nonnegative integer `available` vector; `allocation` and `maximum` matrices with one row per process |

Example CPU-only workload:

```json
{
  "name": "My first experiment",
  "cpu": {
    "processes": [
      {"id": "A", "arrival": 0, "burst": 5},
      {"id": "B", "arrival": 0, "burst": 2},
      {"id": "C", "arrival": 0, "burst": 1}
    ],
    "quantum": 2
  }
}
```

### Input limits

- At most 50 CPU processes, burst at most 10,000, and at most 2,000 Round Robin slices.
- At most 200 page references or disk requests, and 1–20 memory frames.
- At most 30 Banker processes and 10 resource types. Maximum claims must fit total system resources.
- General integer ceiling is 1,000,000. Disk positions range from 0 to `cylinders - 1`.
- JSON input size is at most 1,000,000 bytes. Empty arrays, fractional numbers, booleans in numeric fields, negative values and unknown fields are rejected.

These limits keep interactive traces and reports manageable.

## Algorithms and outputs

| Module | Implemented algorithms | Main comparison |
| --- | --- | --- |
| CPU | FCFS, non-preemptive SJF, Round Robin | Waiting, turnaround, response, utilization and throughput |
| Memory | FIFO, LRU | Faults, hits and hit ratio |
| Disk | FCFS, SSTF, SCAN | Total and average cylinder movement |
| Deadlock | Banker's safety algorithm | Safe/unsafe snapshot, need matrix and one safe sequence |

Each successful execution creates a unique folder under `outputs` containing:

- `report.html` with tables and charts.
- `results.json` with the exact workload, calculated results and traces.
- `metrics.csv` for spreadsheet analysis.
- `traces.txt` for plain-text execution evidence.
- `COMPLETE`, written after all files have been exported successfully.

`outputs/activity.log` records successful runs and errors. A failed export may leave a partial run directory without `COMPLETE`. Retrying creates a fresh directory and preserves earlier runs.

## Project map

| File | Responsibility |
| --- | --- |
| `main.py` | Interactive menu, command-line arguments, file loading, errors and logging |
| `oslab/validation.py` | Input schema, bounds and consistency checks |
| `oslab/engine.py` | Shared entry point and module orchestration |
| `oslab/cpu.py` | CPU scheduling and metrics |
| `oslab/memory.py` | Page replacement |
| `oslab/disk.py` | HDD request ordering |
| `oslab/deadlock.py` | Banker safety check |
| `oslab/reporting.py` | HTML charts and JSON/CSV/text export |
| `run.sh`, `batch.sh` | Bash launch and automated test/workload execution |
| `tests/test_simulator.py` | 33 automated tests with randomized checks |
| `docs/REPORT.md` | Design, assumptions, formulas, results and limitations |
| `docs/UNDERSTAND_AND_DEFEND.md` | Guided code reading, worked examples and viva preparation |
| `docs/TEST_CASES.md` | Test coverage and expected outcomes |
| `evidence/` | Captured test output, batch output and screenshot instructions |

## Tests

```bash
python3 -m unittest discover -s tests -v
```

On Windows use `py -m unittest discover -s tests -v`. The captured run passed all 33 tests. The implementation and Bash flow were tested on Linux with Python 3.12. Windows execution instructions are provided, but this package has not been run on a Windows machine.

## Model assumptions

CPU simulations use one CPU, known burst lengths, no I/O blocking and zero context-switch cost. The utilization interval starts at time 0, including initial idle time. Disk simulations use a finite static queue on an HDD cylinder model. SCAN goes to the physical boundary when it needs to reverse, and stops once all requests are served. A Banker result of unsafe means the algorithm cannot guarantee a completion sequence within declared maximum claims.

The integrated application shares validation, orchestration and reporting. Its modules run independent educational experiments. See the report for what a coupled OS simulator would additionally require.

## Submission preparation

Read the walkthrough, reproduce one sample per module, and add any cover-page details your instructor requires. The assignment screenshot did not specify a report template, deadline or roll number, so those details have not been invented. The package was developed with AI assistance. Describe that assistance accurately if asked and follow your course's attribution requirements.
