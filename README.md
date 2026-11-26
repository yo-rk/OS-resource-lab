# OS Resource Lab

[![Verify OS Resource Lab](https://github.com/yo-rk/OS-resource-lab/actions/workflows/checks.yml/badge.svg)](https://github.com/yo-rk/OS-resource-lab/actions/workflows/checks.yml)

An interactive Operating Systems capstone workbench built with **React, TypeScript, Vite, FastAPI, and Python**, alongside a preserved **Python-and-Bash CLI/batch runner**. Configure workloads, execute deterministic textbook simulations, step forward and backward through decision traces, and compare algorithms side by side on identical inputs.

![OS Resource Lab overview](docs/screenshots/overview.jpg)

---

## Problem Statement and Academic Objectives

Operating system resource-management policies—such as preemptive CPU scheduling, page replacement anomalies, deadlock avoidance, contiguous memory fitting, and disk head scheduling—are difficult to evaluate from static textbook definitions alone. **OS Resource Lab** makes each decision inspectable by pairing validated Python algorithm implementations with step-by-step execution traces, visual timelines, and identical-input comparisons.

**Objectives:**

- Implement deterministic textbook models across five core OS resource-management domains.
- Expose every decision through immutable step-by-step traces and interactive visualizations.
- Compare competing policies on identical workloads without changing inputs between runs.
- Support reproducible experiments via portable JSON scenario files, CSV exports, Bash batch automation, and cross-platform CI tests.

**Scope note:** These are educational simulations. They neither measure nor control the host operating system, and require no accounts, databases, or external network services at runtime after installation and build.

---

## Simulation Labs and Supported Policies

| Lab | Implemented Algorithms and Policies | Key Visualizations and Features | Curated Results |
| --- | --- | --- | --- |
| **CPU Scheduling** | FCFS, SJF (non-preemptive), SRTF, Round Robin, Priority (non-preemptive), Preemptive Priority | Gantt timeline, dispatch-time ready queue, process state cards, per-process metrics | [cpu-scheduling.md](docs/results/cpu-scheduling.md) |
| **Page Replacement** | FIFO, LRU, Optimal | Physical frame snapshots, hit/fault history, Belady's anomaly preset | [page-replacement.md](docs/results/page-replacement.md) |
| **Banker's Algorithm** | Safety check and resource request evaluation | Need matrix, Work/Finish trace, safe sequence, tentative grant/rollback | [bankers-algorithm.md](docs/results/bankers-algorithm.md) |
| **Memory Allocation** | First Fit, Best Fit, Worst Fit | Address-space map, block splitting, adjacent-hole coalescing, external fragmentation indicator | [memory-allocation.md](docs/results/memory-allocation.md) |
| **Disk Scheduling** | FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK | Head movement SVG plot, service order trace, boundary and wrap-travel accounting | [disk-scheduling.md](docs/results/disk-scheduling.md) |

Every lab includes editable inputs, two built-in presets, forward/backward step playback with speed control, step explanations, side-by-side policy comparison tables, browser `localStorage` scenario persistence, JSON scenario import/export, and CSV export.

### Application Screenshots

| CPU Scheduling (SRTF Playback) | CPU Algorithm Comparison |
| :---: | :---: |
| ![CPU Scheduling SRTF simulation](docs/screenshots/cpu-scheduling.jpg) | ![CPU Algorithm Comparison](docs/screenshots/cpu-comparison.png) |

| Page Replacement (Belady's Anomaly) | Banker's Algorithm (Granted Request) |
| :---: | :---: |
| ![Page Replacement FIFO 4 frames](docs/screenshots/page-replacement.png) | ![Banker's Algorithm safety trace](docs/screenshots/bankers-algorithm.png) |

| Memory Allocation (Coalescing) | Disk Scheduling (SCAN Head Path) |
| :---: | :---: |
| ![Memory Allocation First Fit map](docs/screenshots/memory-allocation.png) | ![Disk Scheduling SCAN plot](docs/screenshots/disk-scheduling.png) |

---

## Curated GitHub-Visible Results (No Setup Required)

All simulation results, traces, comparison tables, and exported scenario/CSV artifacts can be inspected directly on GitHub under [`docs/results/`](docs/results/README.md):

- [CPU Scheduling Results](docs/results/cpu-scheduling.md) ([Scenario JSON](docs/results/exports/cpu-morning-queue.json) · [Comparison CSV](docs/results/exports/cpu-comparison.csv))
- [Page Replacement Results](docs/results/page-replacement.md) ([3-Frame JSON](docs/results/exports/pages-belady-3frames.json) · [4-Frame JSON](docs/results/exports/pages-belady-4frames.json))
- [Banker's Algorithm Results](docs/results/bankers-algorithm.md) ([Safe Scenario JSON](docs/results/exports/banker-safe-system.json))
- [Memory Allocation Results](docs/results/memory-allocation.md) ([Scenario JSON](docs/results/exports/allocation-fragmentation-trap.json) · [Comparison CSV](docs/results/exports/allocation-fragmentation-comparison.csv))
- [Disk Scheduling Results](docs/results/disk-scheduling.md) ([Scenario JSON](docs/results/exports/disk-across-platter.json) · [Comparison CSV](docs/results/exports/disk-comparison.csv))

A preserved **standalone CLI HTML report** generated by `main.py` on `samples/baseline.json` is included at [`example_report.html`](example_report.html) (covers the original 4-module CLI subset; see [Python-and-Bash CLI Workflow](#python-and-bash-cli-workflow)).

---

## Architecture and Data Flow

- **Technology stack:** Python 3.10+, FastAPI, Uvicorn, Pydantic (backend/simulation); React 19, TypeScript 5.8, Vite 6, Lucide icons (frontend); Bash (`start.sh`, `run.sh`, `batch.sh`).
- **Execution flow:**
  1. The React frontend edits workload inputs and posts `{"module", "algorithm", "data"}` to `POST /api/simulate`.
  2. `backend/app.py` delegates to `oslab/lab.py`, which validates bounds/types (`oslab/validation.py`), runs the requested policy plus all comparison policies on deep copies of the same workload, and returns immutable step snapshots and full-run metrics.
  3. Playback in the UI updates only the selected trace index—it never mutates algorithm state. Any input edit clears stale results and increments a request-generation token to discard out-of-order responses.
  4. In production, FastAPI serves both `/api/*` and the compiled `dist/` frontend on one origin (`127.0.0.1:8000`). In development, Vite (`127.0.0.1:5173`) proxies `/api` to FastAPI (`127.0.0.1:8000`).

Full technical details, mathematical formulas, tie-breaking conventions, bounds, and complexity analysis are documented in [`docs/REPORT.md`](docs/REPORT.md).

---

## Prerequisites and Installation

**Prerequisites:** Python 3.10+ (with `venv`) and Node.js 22+ with `npm`.

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
npm run build
.\.venv\Scripts\python.exe launch.py
```

Open **http://127.0.0.1:8000** if your browser does not open automatically. Keep the terminal open and press **Ctrl+C** to stop the server.

Subsequent runs need only:

```powershell
.\.venv\Scripts\python.exe launch.py
```

(`start.ps1` is also included if PowerShell script execution is permitted.)

### Linux / macOS (Bash)

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci
npm run build
bash start.sh
```

Open **http://127.0.0.1:8000** and press **Ctrl+C** to stop. Subsequent runs use `bash start.sh`.

### Development Mode

```powershell
# Windows
.\.venv\Scripts\python.exe launch.py --dev
```

```bash
# Linux / macOS
.venv/bin/python launch.py --dev
```

Useful launcher flags: `--no-browser`, `--host 127.0.0.1`, `--port 8010` (production port, or dev frontend port).

---

## JSON Import and Export Formats

The GUI and the CLI use **two distinct JSON formats**:

### 1. GUI Scenario JSON (for **Import JSON** / **Export JSON** in the web app)

Wraps a single lab configuration (`version: 1`, under 100 KB) and is validated via `POST /api/validate`:

```json
{
  "version": 1,
  "name": "Belady anomaly (3 frames)",
  "module": "pages",
  "algorithm": "FIFO",
  "data": {
    "frames": 3,
    "references": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
  }
}
```

Valid `module` values are `"cpu"`, `"pages"`, `"banker"`, `"allocation"`, and `"disk"`. Exported scenarios from the GUI can be re-imported directly or found under [`docs/results/exports/`](docs/results/exports/).

### 2. CLI Multi-Module Workload JSON (`samples/*.json` for `main.py`)

Multi-module workload dictionaries (`name`, plus any subset of `cpu`, `memory`, `disk`, `deadlock`) used by `python main.py --input samples/baseline.json`. See [`samples/`](samples/) and [`docs/legacy/CLI_README.md`](docs/legacy/CLI_README.md).

---

## Verification and Automated Testing

Run the automated test suite and production build:

```powershell
# Windows
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
npm run build
```

```bash
# Linux / macOS
.venv/bin/python -m unittest discover -s tests -v
npm run build
```

**Verified CI and local status:**

- **GitHub Actions CI passed on both Ubuntu and Windows** ([Workflow Run `45875648564`](https://github.com/yo-rk/OS-resource-lab/actions/runs/45875648564) on commit `af3cdd12d6f7260f72f46b1249d75025ab2`), executing all `59` Python tests and `npm run build` on `ubuntu-latest` and `windows-latest`.
- **59 / 59 Python `unittest` cases passed locally** on Windows (`tests/test_simulator.py` and `tests/test_lab.py`), including under simulated `cp1252` legacy console encoding (`PYTHONUTF8=0`). Captured log: [`evidence/test_results.txt`](evidence/test_results.txt).
- **TypeScript type-checking (`tsc --noEmit`), Prettier formatting check, and Vite production build (`npm run build`) passed** on Windows.
- **Dependency checks:** `pip check` found no broken requirements; `npm audit` reported 0 vulnerabilities across 121 dependencies.

See [`docs/VERIFICATION.md`](docs/VERIFICATION.md) for current verification records and [`docs/legacy/evidence/`](docs/legacy/evidence/batch_run.txt) for historical Bash/CLI batch evidence.

---

## Repository Structure

```text
os_resource_lab/
├── .github/workflows/checks.yml   # Windows & Ubuntu CI test/build workflow
├── backend/app.py                 # FastAPI routes and static dist/ serving
├── docs/
│   ├── results/                   # GitHub-visible results & exported JSON/CSV
│   ├── screenshots/               # Genuine application screenshots
│   ├── legacy/                    # CLI/Bash guide and historical Bash evidence
│   ├── REPORT.md                  # Consolidated academic report (specs, API, formulas, complexity)
│   └── VERIFICATION.md            # Cross-platform CI, local test, and QA records
├── evidence/                      # Current test and production smoke logs
├── frontend/                      # React + TypeScript + Vite source
├── oslab/                         # Core simulation engine, validation, reporting
├── samples/                       # Bundled multi-module CLI sample JSONs
├── tests/                         # 59 automated unit, property, API & CLI tests
├── example_report.html            # Standalone HTML report from CLI baseline run
├── launch.py                      # Cross-platform GUI launcher
├── main.py                        # Python CLI & interactive menu entry point
├── package.json / package-lock.json
├── requirements.txt / requirements-lock.txt
└── start.ps1 / start.sh / run.sh / batch.sh
```

---

## Known Limitations

- **Simulation scope:** Single CPU, integer ticks, known burst lengths, zero context-switch overhead, no I/O blocking, static disk request queues, and no memory compaction.
- **Bounded inputs:** Workload sizes are capped (e.g., up to 30 CPU processes, 2,000 total CPU burst ticks, 12 frames, 100 page/disk requests, 12 Banker processes, 6 resource types) to keep traces responsive.
- **Browser persistence:** Saved scenarios are stored in browser `localStorage` per origin (up to 30 scenarios); use **Export JSON** for portable backups.
- **Localhost design:** Intended for local single-user academic demonstration on loopback (`127.0.0.1`); public multi-user deployment would require authentication, rate limiting, and operational hardening.

---

## Technical Documentation

- [Academic Project Report (Architecture, Algorithms, Formulas & Complexity)](docs/REPORT.md)
- [Verification Record (CI, Local Tests & QA)](docs/VERIFICATION.md)
- [Curated Lab Results](docs/results/README.md)

## Python-and-Bash CLI Workflow

The integrated Python-and-Bash CLI workflow remains functional via `main.py` (`python main.py --input samples/baseline.json`) and Bash scripts (`run.sh`, `batch.sh`). [`example_report.html`](example_report.html) is a standalone HTML report generated by that CLI workflow. Usage instructions and historical Bash execution logs are preserved under [`docs/legacy/CLI_README.md`](docs/legacy/CLI_README.md) and [`docs/legacy/evidence/`](docs/legacy/evidence/batch_run.txt).

## License

No `LICENSE` file is currently committed. Choose and add a license (for example, MIT with the copyright holder's name) before permitting third-party reuse.
