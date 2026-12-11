# RAILMIND AI roadmap

Work proceeds in small phases. Each phase has a reviewable result and a verification checkpoint before the next phase starts.

| Phase | Result | Checkpoint |
| --- | --- | --- |
| 1. Scope and architecture | Repository skeleton, boundaries, technology choices, data policy, and setup | Fresh environment installs; API health check and project checks pass |
| 2. Network and persistence | Small synthetic corridor, MySQL schema, migrations, and seeded records | Schema can be created; seed data is repeatable |
| 3. Digital twin | Deterministic train routing and movement through the synthetic network | Identical inputs produce the same event timeline and route summaries |
| 4. Disruptions | Injected delay, blocked segment, and simple propagation rules | Baseline and disrupted runs compare with explainable event traces |
| 5. Track inspection | Synthetic samples, a baseline detector, and an optional OpenCV decoder | Output records source, detector, heuristic score, and limitations |
| 6. Analytics and copilot | Scenario metrics and a bounded, read-only copilot over simulated results | Metrics reconcile to events; copilot answers only from approved run summaries |
| 7. Dashboard | React UI for network, scenario, inspection, and analytics views | UI exercises documented API contracts |
| 8. Portfolio release | Documentation, demo scenario, screenshots, reproducible setup, and repository review | A clean clone can run the demo; no secrets or restricted data are present |

## Phase 1 completion criteria

- Scope, non-goals, module responsibilities, system flow, and stack are documented.
- Starter directories follow the planned module boundaries.
- Local setup and optional database/vision steps are documented.
- The API health endpoint and automated check can run without a database.
- The data policy clearly excludes confidential and internal CRIS material.

## Phase 2 checkpoint

- [x] Synthetic stations, physical links, and timetable records are defined.
- [x] MySQL tables and an Alembic migration are included.
- [x] Seeding is repeatable and the read-only network endpoint is covered by tests.
- [x] Run the migration and seed against the local MySQL Server; the network API returns those records.

## Phase 3 checkpoint

- [x] NetworkX selects a minimum-running-time route for each active service.
- [x] SimPy emits deterministic departure, segment entry/exit, and arrival events.
- [x] The read-only demo simulation endpoint and automated tests are included.
- [x] Review the demo simulation response at /api/v1/simulation/demo; it returns two completed train runs.

## Phase 4 checkpoint

- [x] Injected departure delays are compared against a capacity-aware baseline.
- [x] Waiting on a single-track segment can propagate delay to a following service.
- [x] A blocked segment can reroute a service or report it as cancelled when no path remains.
- [x] The demo endpoint and automated tests cover both disruption types.
- [x] Review /api/v1/disruptions/demo; the API returned the baseline and disrupted scenario data.

## Phase 5 checkpoint

- [x] A clear sample and a known synthetic dark-line sample are generated deterministically.
- [x] Detector output records synthetic provenance, detector ID, heuristic score, bounding box, and limitations.
- [x] Optional OpenCV decoding and separate optional YOLO dependencies are documented.
- [x] The inspection demo endpoint and automated tests are included.
- [x] Review /api/v1/inspection/demo; both synthetic samples and expected findings were returned.

## Phase 6 checkpoint

- [x] Baseline punctuality, running-time, and event metrics are returned by the analytics API.
- [x] Disruption aggregates reconcile to per-service impact results.
- [x] The copilot answers bounded questions with evidence from the seeded synthetic runs.
- [x] Unsupported questions return a constrained fallback; no arbitrary SQL or external data is used.
- [x] Automated tests, Ruff, and Python compilation pass.
- [x] Review /api/v1/analytics/demo and /api/v1/copilot/demo before starting Phase 7.

## Phase 7 checkpoint

- [x] Responsive React + TypeScript + Vite dashboard added in `frontend/` using the `/api` dev proxy to `http://127.0.0.1:8000`.
- [x] Read-only views cover network, simulation, disruptions, synthetic inspection metadata, analytics, and the bounded copilot.
- [x] Views clearly mark synthetic data and educational limits, with loading and API error states.
- [x] `npm run build` (`tsc --noEmit && vite build`) passes from `frontend/`.
- [x] Open and review the dashboard in a browser; the corridor page loaded 4 stations, 3 track segments, and 2 services.

## Phase 8 checkpoint

- [x] Root README documents backend and dashboard setup, API routes, and project boundaries.
- [x] Portfolio demo walkthrough and final release checklist are documented.
- [x] Python tests, Ruff, Python compilation, and the frontend production build pass.
- [x] `.env`, local environments, frontend dependencies, and generated build files are excluded by `.gitignore`.
- [x] Initial local commit created; staged paths excluded `.env` and generated frontend files, and the staged whitespace check passed.
- [x] Verify a fresh local clone: dependency setup, 23 tests, Ruff, Python compilation, `npm ci`, and the frontend production build pass.
- [ ] Capture and add final portfolio screenshots after choosing which views to publish.
- [ ] Review staged files and repository history before any public GitHub release.

## Delivery rule

Do not begin the next phase until the current phase's checkpoint is reviewed. Record any changed assumptions in the architecture or roadmap.
