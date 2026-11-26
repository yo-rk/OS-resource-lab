# Verification record — 26 November 2026

## Executed checks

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

- Execution and browser QA took place in a managed **Linux** workspace with Python 3.12 and Node 24, not on the owner's Windows laptop.
- Windows commands and a Windows/Ubuntu GitHub Actions matrix are supplied. That workflow has **not** been run on GitHub and no Windows execution is claimed.
- Browser QA was direct interaction through the available browser tools. The repository includes a repeatable manual demo/checklist; no claim is made that an unattended browser test suite ran in CI.
- Layout was visually inspected at the available desktop browser size. Responsive CSS is included; a physical mobile-device test was not performed.
- A dependency deprecation warning from Starlette's httpx test-client compatibility appeared; it did not fail tests. Exact installed versions are recorded in `requirements-lock.txt`.
- The workspace preview is temporary and runs remotely. Its localhost URL is not a server on the user's laptop. The preview can stop when the workspace/session is recycled; local installation is the durable way to run it.
- No GitHub push or public deployment has been performed.

## Model limitations

No context-switch overhead, I/O blocking, multiple CPUs, live OS telemetry, memory compaction, or remote collaboration. Inputs are intentionally bounded. Saved scenarios belong to a browser profile and origin. See ALGORITHMS.md for each policy's exact conventions.
