# Verification record — 26 November 2026

## Executed checks (Windows pre-release verification & GitHub Actions fix)

- **Initial GitHub Actions run (`yo-rk/OS-resource-lab`):**
  - `ubuntu-latest` (`Python 3.12`, `Node 22`): **59 / 59** Python tests passed and `npm run build` succeeded.
  - `windows-latest` (`Python 3.12`): **57 / 59** passed; `test_cli_success_and_invalid_json` and `test_interactive_menu_recovers` failed with `UnicodeEncodeError: 'charmap' codec can't encode character '\u2192'` at `main.py:33` when printing Banker's safe sequence (`→`) under redirected `cp1252` stdout.
- **Root-cause fix in `main.py`:** Added stream-aware `safe_print()` (preserves UTF-8 `→` on UTF-8 streams, degrades `→` to `->` and safely replaces other unencodable characters on legacy encodings such as `cp1252`/`cp437` without producing mojibake in `subprocess.run(..., text=True)` pipes) and set `encoding='utf-8'` on `logging.basicConfig` for `activity.log`. HTML (`report.html`) and JSON (`results.json`) exports continue to preserve Unicode `→`.
- **Post-fix local verification (Windows 11, `Python 3.14.3`):**
  - **59 / 59 Python tests passed** under the default local environment (`Ran 59 tests in 2.018s`, see [`evidence/test_results.txt`](../evidence/test_results.txt)).
  - **59 / 59 Python tests passed** under simulated legacy Windows console/pipe encoding (`PYTHONIOENCODING=cp1252`, `PYTHONUTF8=0`; `Ran 59 tests in 2.134s`).
  - Verified UTF-8 stdout preservation (`P1 → P3 → P0 → P2 → P4`), `cp1252` fallback (`P1 -> P3 -> P0 -> P2 -> P4`), non-ASCII custom workload names/paths under `cp1252`, and intact Unicode `→` inside generated `report.html` and `results.json`.
- **TypeScript check (`tsc --noEmit`), Prettier formatting check, and Vite production build (`npm run build`) passed** on Windows (`Node v25.8.2`, `npm 11.11.1`).
- **Dependency checks passed:** `pip check` reported no broken requirements; `npm audit` reported `0` vulnerabilities across 121 packages.
- **Live local production server verified:** FastAPI + built `dist/` served HTTP `200` on `/` and `/api/health`, and `POST /api/simulate` returned accurate results (including Belady FIFO 9 faults and CPU SRTF comparisons).
- **JSON validation & CLI samples verified:** All 4 bundled `samples/*.json` files passed `main.py` into a temporary output directory; 34 valid/invalid API JSON edge-case payloads returned expected HTTP `200` / `422` responses.
- **Clean archive verification:** Exporting tracked files via `git archive` to a clean temporary directory passed all 59 Python tests and CLI execution.
- **Browser automation note:** Live Chrome DevTools (`chrome_devtools` MCP) could not attach during the Windows release pass because Chrome remote debugging (`DevToolsActivePort`) was not active; interactive browser workflows listed below reflect the earlier 26 November 2026 Linux QA pass.

## Executed checks (earlier Linux QA pass)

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

## Limits of verification

- The earlier browser QA and Bash launcher checks took place in a managed **Linux** workspace (Python 3.12, Node 24). Subsequently, all 59 automated Python tests, `tsc --noEmit`, `prettier --check`, `npm run build`, `pip check`, `npm audit`, live local production HTTP serving, CLI sample execution, and clean `git archive` test/CLI checks were verified on **Windows** (Python 3.14.3, Node v25.8.2).
- The GitHub Actions workflow (`.github/workflows/checks.yml`) ran once on the initial `yo-rk/OS-resource-lab` push (`ubuntu-latest` passed `59/59` + build; `windows-latest` failed `2/59` on `cp1252` stdout before the `main.py` fix). The corrective commit has **not** yet been pushed, so remote `windows-latest` GitHub Actions verification of the fix is pending push. Bash scripts (`start.sh`, `run.sh`, `batch.sh`) were not re-executed on Windows.
- Live Chrome DevTools (`chrome_devtools` MCP) could not attach during the Windows pass because Chrome remote debugging (`DevToolsActivePort`) was unavailable; browser workflows above were verified during the earlier Linux QA pass.
- Browser QA was direct interaction through the available browser tools. The repository includes a repeatable manual demo/checklist; no claim is made that an unattended browser test suite ran in CI.
- Layout was visually inspected at the available desktop browser size. Responsive CSS is included; a physical mobile-device test was not performed.
- A dependency deprecation warning from Starlette's httpx test-client compatibility appeared; it did not fail tests. Exact installed versions are recorded in `requirements-lock.txt`.
- The workspace preview is temporary and runs remotely. Its localhost URL is not a server on the user's laptop. The preview can stop when the workspace/session is recycled; local installation is the durable way to run it.
- The corrective `main.py` fix and updated verification records remain uncommitted locally pending user commit and push.

## Model limitations

No context-switch overhead, I/O blocking, multiple CPUs, live OS telemetry, memory compaction, or remote collaboration. Inputs are intentionally bounded. Saved scenarios belong to a browser profile and origin. See ALGORITHMS.md for each policy's exact conventions.
