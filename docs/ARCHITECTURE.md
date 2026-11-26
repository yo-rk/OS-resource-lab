# Architecture

## Data flow

1. React holds editable workload data, selected policy and preset.
2. `POST /api/simulate` validates the workload through `oslab.lab.validate_data`.
3. The appropriate runner returns deterministic snapshots and full-run metrics. Existing FCFS/SJF/Round Robin, FIFO/LRU, safety-check and basic disk functions are reused.
4. The service computes comparison metrics from independent copies of the same workload.
5. React renders a selected snapshot. Playback moves only the index; backward stepping cannot mutate history.
6. CSV and JSON exports are generated locally. Saved scenarios use localStorage; no server database exists.

## Files

- `frontend/src/data.ts`: module metadata, two presets per lab, model explanations.
- `Editors.tsx`: input tables, integer fields, reference strings, memory operations and Banker requests.
- `Visuals.tsx`: SVG Gantt/head/memory charts, frame and process states, reusable result tables.
- `main.tsx`: navigation, simulation requests, invalidation, playback, comparisons, import/export and persistence.
- `style.css`: responsive design. Below 700 px the sidebar becomes a drawer.
- `oslab/lab.py`: GUI boundary validation and deterministic trace generation; never changes input objects.
- `backend/app.py`: FastAPI routes and production static mount.
- `launch.py`: starts production server or a development server pair; readiness check and child cleanup.

## API

`GET /api/health` → `{"status":"ok","mode":"simulation"}`.

`POST /api/validate` accepts the same body as simulate and validates a scenario without running it.

`POST /api/simulate` body:

```json
{"module":"pages","algorithm":"FIFO","data":{"frames":3,"references":[1,2,3,1,4]}}
```

Response includes `algorithm`, `trace`, `metrics`, and `comparison`. CPU adds `processes`; Banker adds `need`, `sequence`, `unfinished`, `state`, and an optional request `decision`. Validation failures return HTTP 422 with an explanation. Extra envelope fields are rejected.

Module identifiers: `cpu`, `pages`, `banker`, `allocation`, `disk`.

Scenario JSON wraps the API data in `{"version":1,"name":"My experiment","module":...,"algorithm":...,"data":...}`. Imported files must be under 100 KB, version 1, and pass backend validation before replacing editor state.

Note that this single-lab GUI scenario schema differs from the legacy CLI multi-module workload schema under `samples/` (which nests sections by `cpu`, `memory`, `disk`, and `deadlock` for `main.py` and does not include `version` or `algorithm`).

## Race and timer handling

Every input edit invalidates results and increments a generation counter. Late simulation responses with a different generation are ignored. Playback has a single interval managed by a React effect, which cleans it up when stopped or replaced. Navigation and reset stop playback. Preset changes remount draft editors. Imported data is validated before loading.

## Runtime and persistence

Production serves built React assets and `/api` on one origin and port; no CORS configuration is needed. Development Vite proxies API requests to localhost. Browser scenarios persist only for the same browser profile and origin; exporting JSON makes them portable. Clearing site storage removes saved scenarios. The application stores at most 30 named scenarios.

No arbitrary code evaluation, shell execution from browser input, credentials, telemetry, or remote font/CDN dependencies are used. Default server binding is loopback. Public deployment would need a separate deployment and operational review.
