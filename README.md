# OS Resource Lab

An interactive Operating Systems workbench built with **React, TypeScript, Vite, FastAPI, and Python**. Configure a workload, run a deterministic simulation, step through each decision, and compare policies on identical inputs.

![OS Resource Lab overview](docs/screenshots/overview.jpg)

## What you can do

| Lab | Implemented policies and features |
| --- | --- |
| CPU scheduling | FCFS, SJF, SRTF, Round Robin, non-preemptive Priority, preemptive Priority; Gantt chart, ready queue, dispatch states, per-process metrics |
| Page replacement | FIFO, LRU, Optimal; physical frame snapshots, hits/faults/evictions, Belady’s anomaly preset |
| Banker’s algorithm | Need matrix, safety sequence, Work/Finish trace, request evaluation, rollback on rejection, explicit apply on grant |
| Memory allocation | First/Best/Worst Fit; explicit addresses, splitting, deallocation, coalescing, fragmentation indicator |
| Disk scheduling | FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK; movement plots, service order and comparison |

Every lab includes editable inputs, two presets, playback, backward/forward steps, speed control, explanations, comparisons, and CSV export. Save named scenarios in your browser or transfer versioned JSON files between computers.

**These are educational simulations.** They neither measure nor control the host operating system. No accounts, databases, credentials, paid services, or internet access are needed at runtime after dependencies are installed and the frontend is built.

## Quick start on Windows PowerShell

Prerequisites: Python 3.10+ and Node.js 22+ with npm. Open PowerShell in this project folder.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
npm run build
.\.venv\Scripts\python.exe launch.py
```

Open **http://127.0.0.1:8000** if your browser does not open automatically. Keep the terminal open. **Press Ctrl+C in that terminal to stop the application.**

Subsequent starts need only:

```powershell
.\.venv\Scripts\python.exe launch.py
```

`start.ps1` is also provided if your local PowerShell policy permits scripts. The direct Python command above does not require changing that policy.

## Quick start on Ubuntu / Linux

Prerequisites: Python 3.10+ with venv support, Node.js 22+, and npm.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci
npm run build
bash start.sh
```

Open **http://127.0.0.1:8000**. Press **Ctrl+C** to stop. Subsequent starts use `bash start.sh`.

The downloadable release ZIP includes a built `dist/`; you may skip the npm commands if you only want to run that build. Rebuild after editing frontend source. Git ignores `dist/`, so clones must run the build commands.

## Development

```powershell
# Windows
.\.venv\Scripts\python.exe launch.py --dev
```

```bash
# Linux
.venv/bin/python launch.py --dev
```

Development runs Vite at **http://127.0.0.1:5173** and FastAPI at **http://127.0.0.1:8000**. Vite proxies `/api` to Python. One Ctrl+C stops both child processes. `--no-browser` suppresses browser opening. `--port 5174` changes the development frontend port; the development API remains on 8000. In production, `--port 8010` changes the single application's port.

The launcher detects `.venv` automatically. It does not install dependencies or alter data at startup. A port conflict produces a startup error; stop the existing application or choose another port.

## Verification

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
npm run build
```

```bash
.venv/bin/python -m unittest discover -s tests -v
npm run build
```

The optional `requirements-lock.txt` records the exact Python environment used for verification; `requirements.txt` pins the direct dependencies.

The suite includes the original CLI/report tests plus new algorithm and API tests, known answers, randomized invariants, resource conservation, invalid inputs, and request rollback. The build runs TypeScript checking before bundling. GitHub Actions runs both on Windows and Ubuntu.

See [verification evidence](docs/VERIFICATION.md) for what was actually tested, including browser checks and platform limits. Screenshots in this README were captured from the running application.

## Architecture

```text
frontend/src/       React editors, visualizations, playback and local scenario storage
backend/app.py     FastAPI endpoints and static production frontend
oslab/lab.py       Validated, deterministic GUI simulation service
oslab/*.py         Preserved original Python algorithms and CLI/report engine
tests/             Algorithm, invariant, validation, API and original CLI tests
launch.py          Cross-platform startup, readiness check and child cleanup
docs/              Architecture, algorithms, demo, verification and viva guide
```

The browser sends a workload to `/api/simulate`; Python validates it, returns an immutable trace and full-run metrics, and computes every comparison using the same input. Playback changes the selected trace index, not algorithm state. Changing inputs or algorithms clears stale results and stops playback. A request-generation token prevents old API responses from replacing newer edits.

## Try this first

1. Open **CPU Scheduling** → choose **Round Robin** → **Run simulation**.
2. Use play, pause, next, previous, and the timeline slider. Compare algorithms.
3. Open **Page Replacement** → Belady’s anomaly → run FIFO with 3 frames, then 4. Faults rise from 9 to 10.
4. Open **Banker’s Algorithm**, request `[1,0,2]` for P1 in the safe preset, and inspect the granted state before applying it.
5. Save a scenario, reload the page, and load it again. Export JSON to keep a portable copy.

## Documentation

- [Architecture and API](docs/ARCHITECTURE.md)
- [Algorithm conventions and formulas](docs/ALGORITHMS.md)
- [Five-to-seven-minute demo](docs/DEMO.md)
- [Project report](docs/REPORT.md)
- [Viva questions and answers](docs/VIVA.md)
- [Verification and limitations](docs/VERIFICATION.md)

## GitHub publishing

No repository has been created or pushed for you. Create an empty GitHub repository, then run the following from the source directory, substituting your real URL:

```bash
git init
git add .
git commit -m "Build interactive OS Resource Lab"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```

Review `git status` before committing. `.gitignore` excludes `.venv`, `node_modules`, generated outputs, environment files, build output and caches. Screenshots and documentation are included. No license is assumed; choose one before permitting third-party reuse. This Python-backed app cannot run on GitHub Pages alone; GitHub hosts the source, while the application runs locally.

## Preserved original application

`python main.py` and the original Bash scripts still run the older command-line/report workflow. Their original documentation is preserved under `docs/legacy/`; its module coverage and dependency statements describe that older CLI only. The GUI is the main application described above.
