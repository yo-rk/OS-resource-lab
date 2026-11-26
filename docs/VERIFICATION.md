# Verification record — 26–27 November 2026

## Current CI & Windows Verification

- **GitHub Actions CI passed (`ubuntu-latest` and `windows-latest`):** [Workflow Run `45875648564`](https://github.com/yo-rk/OS-resource-lab/actions/runs/45875648564) on corrective commit `af3cdd12d6f7260f72f46b1249d75025ab2` executed all `59` Python tests and `npm run build` cleanly on both platforms.
- **Original Windows CI failure & root-cause fix:** On the initial push, `ubuntu-latest` passed `59/59`, while `windows-latest` (`Python 3.12`) passed `57/59` because `test_cli_success_and_invalid_json` and `test_interactive_menu_recovers` hit `UnicodeEncodeError: 'charmap' codec can't encode character '\u2192'` at `main.py:33` under redirected `cp1252` stdout. Adding stream-aware `safe_print()` in `main.py` (preserving Unicode `→` on UTF-8 streams and falling back to ASCII `->` on `cp1252`/`cp437` pipes) and `encoding='utf-8'` on `activity.log` resolved the issue while keeping Unicode `→` intact in `report.html` and `results.json`.
- **Local Windows verification (Windows 11, `Python 3.14.3`, `Node v25.8.2`):**
  - **59 / 59 Python tests passed** under the default environment ([`evidence/test_results.txt`](../evidence/test_results.txt)) and under simulated legacy `cp1252` console encoding (`PYTHONIOENCODING=cp1252`, `PYTHONUTF8=0`; `Ran 59 tests in 2.134s`).
  - Verified UTF-8 stdout preservation, `cp1252` fallback, non-ASCII custom workload names/paths under `cp1252`, and intact Unicode `→` inside generated `report.html` and `results.json`.
  - **TypeScript check (`tsc --noEmit`), Prettier formatting check, and Vite production build (`npm run build`) passed.**
  - **Dependency checks passed:** `pip check` reported no broken requirements; `npm audit` reported `0` vulnerabilities across 121 packages.
  - **Live local production server verified:** FastAPI + built `dist/` served HTTP `200` on `/` and `/api/health`, and `POST /api/simulate` returned accurate results.
  - **JSON validation & CLI samples verified:** All 4 bundled `samples/*.json` files passed `main.py` into a temporary output directory; 34 valid/invalid API JSON edge-case payloads returned expected HTTP `200` / `422` responses.
  - **Clean archive verification:** Exporting tracked files via `git archive` to a clean temporary directory passed all 59 Python tests and CLI execution.
  - **Application screenshots captured:** Genuine screenshots for all five labs (`cpu-comparison.png`, `page-replacement.png`, `bankers-algorithm.png`, `memory-allocation.png`, `disk-scheduling.png`) were captured against the live `http://127.0.0.1:8000` server using an isolated temporary Edge profile via Chrome DevTools Protocol (`docs/screenshots/`).

## Earlier Linux QA Pass (Pre-Release Development)

- **59 Python tests passed** in the project-local virtual environment: 33 preserved tests plus 26 new GUI-service/API tests.
- **TypeScript check and Vite production build passed.**
- Production launcher smoke test: frontend, JS/CSS assets and API health returned **HTTP 200**. A real HTTP simulation returned the expected FIFO result of 9 faults. Sending Ctrl+C to the launcher stopped the child server and closed its port. See `evidence/production_smoke.txt`.
- Development application opened successfully in the remote Chrome browser through the workspace preview route.

## Browser workflows exercised

| Workflow | Observed result |
| --- | --- |
| Overview and five lab navigation | Each module opened with its inputs and model explanation |
| CPU FCFS and Round Robin | Gantt chart, queue/state cards and full-run results rendered |
| CPU SRTF selection and execution | Preemptive trace and computed results rendered |
| Previous/next step | Explanation moved to the corresponding dispatch interval and back |
| Playback, pause, speed and restart | Index advanced automatically, paused and reset |
| CPU burst = 0 | Readable validation error; no fabricated results |
| Reset inputs and rerun | Preset values restored and simulation completed |
| Algorithm comparisons | Tables populated with identical-workload metrics |
| CPU execution trace | Interval rows shown, distinct from per-process summary |
| Save scenario and reload | Saved CPU scenario remained available |
| JSON export and import | Download completed; importing that exact file restored the scenario |
| Comparison CSV export | Download completed |
| FIFO Belady preset | 9 faults with 3 frames; 10 with 4 |
| Optimal page replacement | Frame and reference-history visualization rendered |
| Banker safe and unsafe presets | Correct status, Need and Work trace |
| Banker P1 request [1,0,2] | Granted; applying loaded the candidate state |
| Banker P4 request [3,3,0] | Rejected as unsafe; original state retained |
| Add/remove resource column | Matrices and Available vector changed together; rerun succeeded |
| Memory allocation and free | Address map and explained deallocation/coalescing steps rendered |
| Disk C-SCAN and comparison | Head path rendered; known policy totals matched tests |

Actual application screenshots are in `docs/screenshots/`. These are not mockups. During QA, fixes included replacing CPU summary rows in the trace tab with actual interval rows, resetting scroll on lab navigation, synchronizing resource-column drafts, and rendering nested trace data as readable text.

## Historical CLI & Bash Evidence

Preserved historical evidence from the initial Python-and-Bash CLI milestone (33 tests, 4 sample batch workloads, and launcher path-with-spaces verification) is located under [`docs/legacy/evidence/`](legacy/evidence/batch_run.txt):
- [`docs/legacy/evidence/batch_run.txt`](legacy/evidence/batch_run.txt) — `batch.sh` execution running the 33-test suite and all 4 sample workloads.
- [`docs/legacy/evidence/launcher_check.txt`](legacy/evidence/launcher_check.txt) — `run.sh` verification invoked from `/tmp` with spaces in the output path.

## Limits of verification

- **Cross-platform coverage:** Automated Python tests (`59/59`) and Vite production builds are verified on both `ubuntu-latest` and `windows-latest` in GitHub Actions ([Run `45875648564`](https://github.com/yo-rk/OS-resource-lab/actions/runs/45875648564)). Bash scripts (`start.sh`, `run.sh`, `batch.sh`) are verified on Linux (see historical evidence under `docs/legacy/evidence/`), not executed natively on Windows.
- **Browser QA:** Interactive end-to-end workflows were exercised during the earlier Linux QA pass; on Windows, the live local server (`http://127.0.0.1:8000`) was driven via an isolated headless Edge CDP session to verify populated UI rendering and capture the five lab screenshots in `docs/screenshots/`.
- **Mobile & CI UI tests:** Responsive CSS is included, and screenshots/layout were inspected at desktop viewports (`1440px` wide); no unattended browser test suite runs in CI and no physical mobile device test was performed.
- **Test warning:** A non-fatal `StarletteDeprecationWarning` regarding `httpx` vs `httpx2` appears during `fastapi.testclient` runs (`requirements-lock.txt` records exact pinned versions).

## Model limitations

No context-switch overhead, I/O blocking, multiple CPUs, live OS telemetry, memory compaction, or remote collaboration. Inputs are intentionally bounded. Saved scenarios belong to a browser profile and origin. See [REPORT.md](REPORT.md) for each policy's exact conventions.
