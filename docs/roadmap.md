# RAILMIND AI roadmap

> Phase 2–8 checklists record the original fictional prototype. Phase 9 replaced its seeded sample with a dated public timetable snapshot and revised the disruption outcomes; use the Phase 9 docs and current API results for today's behavior.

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
| 9. Personal dashboard upgrades | Public timetable snapshot, refreshed design/charts, and local account roles | Sources are attributed; simulated values remain distinct; auth and frontend checks pass |
| 10. Network explorer and admin analytics | 59 public stations, 24 dated services, station/train drill-downs, richer charts, expanded copilot, and admin exports | Seed/migration, backend checks, and frontend build pass; review the interactive browser views |
| 11. National catalogue and theme polish | Searchable nationwide public records, explicit train numbers, admin timetable export, and persisted light/dark theme | Data snapshot, migration/seed, role checks, backend suite, frontend build, and both themes reviewed |
| 12. Usability and railway zone explorer | Two account roles, clearer map, zonal summaries, simpler scenario views, and refined sign-in/dashboard copy | Migration, role enforcement, zone coverage note, responsive UI, and browser review pass |
| 13. Inspection gallery and sign-in polish | Home-only banner, compact sign-in layout, custom rail/signal brand mark, and attributed real public track-photo references | Frontend build passes; source/license attribution is documented; gallery is explicitly not model inference |
| 14. Sustainability, resilience, and deployable web app | Official annual energy benchmarks, transparent calculator, modeled disruption comparison, and one-container production packaging | Sources and assumptions visible; site/API share one origin; a free Render + Neon deployment can migrate, seed once, and serve a generated URL |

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
- [x] Read-only views cover network, simulation, disruptions, track inspection references, analytics, and the bounded copilot.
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

## Phase 9 checkpoint

- [x] Replace fictional corridor and service labels with public route stations and trains 20171/20172.
- [x] Show the dated station-by-station scheduled timetable, provenance, and no-live-status note.
- [x] Refresh dashboard styling and add an original local railway hero image, schedule deviation chart, and punctuality donut.
- [x] Add signup/login, Argon2 password hashes, short-lived bearer tokens, and admin-only role management; current roles are viewer/admin.
- [x] Allow admins to run bounded, temporary what-if simulations; viewer requests are rejected server-side.
- [x] Confirm public signup cannot choose an elevated role and protected endpoints reject unsigned requests.
- [x] Backend tests, Ruff, Python compilation, and frontend production build pass.
- [ ] Apply the local migration, reseed, create the first admin, and review sign-in/dashboard in the browser.

## Phase 10 checkpoint

- [x] Curate a static, attributed public network of 59 stations, 24 train schedules, and 103 illustrative graph links.
- [x] Preserve per-service source and snapshot date, full published endpoints, and corridor-slice flags; add station coordinates/zone/former-code metadata.
- [x] Add clickable/searchable station and train exploration with detail panels and expanded stop timetables.
- [x] Expand admin what-if controls to all seeded trains and model links; timetable rows remain read-only.
- [x] Add service-type mix, station stop-frequency, scheduled departure-hour, and baseline/disruption comparison charts.
- [x] Extend the bounded copilot to station, train, network totals, and source questions with evidence and unsupported-query behavior.
- [x] Add admin overview metrics, role filters/search, account refresh, and public network JSON / timetable CSV export.
- [x] Apply migration 0003 and seed the local MySQL database with 59 stations, 103 links, and 24 services.
- [x] Backend tests (26 passed), Ruff, Python compilation, and frontend production build pass.
- [ ] Sign in and review the expanded station/train explorer, charts, copilot answers, and admin console in the browser.

## Phase 11 checkpoint

- [x] Build the usable public source snapshot: 8,990 station records, 4,995 schedules, 380,034 stops, and 9,984 inferred links; do not claim exhaustive/current coverage.
- [x] Search the full catalogue by train name/number, open station/train details, and display train numbers on cards and timetable detail.
- [x] Keep 21 chosen example services for bounded simulations; the national catalogue is not sent into the simulator as one operating network.
- [x] Add admin-only CSV export for the static public timetable and preserve viewer/admin authorization.
- [x] Add a persisted light/dark theme toggle with matching dashboard and sign-in styles.
- [x] Apply migration 0004 and seed the local database: 8,990 stations, 4,995 schedules, 380,034 stops, and 9,984 inferred links; accounts preserved.
- [ ] Review the national map, station/train details, train numbers, charts, admin export, and both themes in the browser.

## Phase 12 checkpoint

- [x] Remove the global footer copy and add a prominent RAILMIND AI sign-in image title.
- [x] Improve dark-mode account-name contrast and reduce the role model to Admin and Viewer; migrate former editor accounts to Viewer.
- [x] Compact simulation and disruption route summaries while keeping full route/event detail available on demand.
- [x] Preserve geographic map proportions, default to station points, and make illustrative links optional.
- [x] Add zone cards and searchable station browsing from source-provided zone labels, with unassigned and unmatched coverage disclosed.
- [x] Open detailed station profiles, load stopping schedules in pages, and display a selected train's full stored stop timetable.
- [x] Review the sign-in brand and account-name contrast in light and dark themes.
- [ ] Apply the two-role migration; review the zone and map views in the browser after starting MySQL.

## Phase 13 checkpoint

- [x] Keep the large railway hero image on the home/corridor tab only.
- [x] Move sign-in branding and artwork to the top and compact the account form for common laptop heights.
- [x] Replace the text-only RM tile with an original rail-and-signal SVG mark.
- [x] Replace the frontend synthetic inspection cards with six real public rail-surface photos and their test-split source annotation boxes.
- [x] Add dataset attribution, reported license details, original filenames, and clear non-inference / non-operational limits.
- [ ] Run the frontend production build and review sign-in, home, and inspection layouts in a browser.
- [ ] Train and validate a RAILMIND-specific inspection model before presenting any detected findings as model predictions.

## Phase 14 checkpoint

- [x] Add systemwide FY 2024–25 electrification, solar, and wind indicators with a direct official Annual Report source.
- [x] Compare FY 2023–24 and FY 2024–25 passenger/mixed and goods/mixed specific-energy values, preserving the report's units.
- [x] Add an editable gross-mass/distance calculator whose output is labeled as an annual-average educational estimate, not actual train energy or emissions.
- [x] Show baseline-versus-disrupted schedule deviation from existing what-if runs, clearly labeled as modeled output.
- [x] Prepare a multi-stage Docker image that serves the Vite frontend and FastAPI from one origin; migrate and seed only when a deployment database is empty.
- [x] Prepare free Render + Neon deployment configuration with PostgreSQL support, secret setup, first-admin bootstrap, and documented free-tier limits.
- [ ] Build and review the production image and sustainability page in light/dark and mobile layouts.
- [ ] Create the hosted project, attach a persistent MySQL service, bootstrap the administrator, and review the generated public URL.

Historical delay prediction remains a future data-audit phase: only add a model after an appropriately licensed, traceable, sufficiently representative historical dataset is selected. The public schedule snapshot alone cannot train a real delay predictor.

## Delivery rule

Do not begin the next phase until the current phase's checkpoint is reviewed. Record any changed assumptions in the architecture or roadmap.
