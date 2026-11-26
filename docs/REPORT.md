# OS Resource Lab — project report

## Problem and objectives

Operating-system decisions are difficult to observe through definitions or static worked examples. This project makes those decisions inspectable through configurable workloads, deterministic traces, graphical state views, and side-by-side policy comparisons.

The objectives are to implement correct textbook models, connect them to an interactive GUI, explain assumptions and results, preserve reproducible experiments, and support a straightforward offline classroom demonstration after setup.

## Scope

The application covers six CPU policies, three page-replacement policies, Banker’s safety and request evaluation, three variable-hole allocation policies, and six disk-scheduling policies. It is a simulator; it does not replace the kernel or measure real-machine scheduling.

## Implementation

React and TypeScript provide editors and presentation. SVG provides time, address and head-movement visualizations. FastAPI exposes a validated Python simulation service. Correct existing Python functions were retained and expanded through a new service layer. Production serves both API and the built frontend from one local process.

Each run produces full results and independent snapshots. Playback selects snapshots without re-executing the algorithm. Edits invalidate stale results; delayed responses are guarded by a generation token. Browser storage retains named scenarios and JSON makes them portable. CSV exports preserve results for review.

## Validation

The suite contains original CLI/report coverage plus new known-answer, edge-case, invariant, validation and API tests. Examples include CPU-time conservation, Optimal paging bounds, Banker rollback, memory-byte conservation, disk-request conservation, malformed requests and invalid matrix dimensions. Actual verification evidence and browser coverage are recorded separately in VERIFICATION.md.

## Results and interpretation

The application supports all specified modules with real calculations and interactive traces. Policy outcomes depend on workload and conventions; no universal best algorithm is claimed. The included Belady workload demonstrates that FIFO faults can increase from 9 to 10 when frames increase from 3 to 4.

## Limitations and future work

There is no I/O blocking, context-switch overhead, multiprocessor scheduling, live OS telemetry, memory compaction, or remote collaboration. Workloads are intentionally bounded for responsive visualization. Future extensions could add aging, I/O-aware scheduling, additional memory models, and shareable scenario links. Windows startup instructions are supplied; actual verification-platform details are stated in VERIFICATION.md.

## Conclusion

OS Resource Lab connects textbook resource-management policies to repeatable experiments and visible state changes. Its primary educational value is explaining why a decision was made and how changing the workload changes the outcome.
