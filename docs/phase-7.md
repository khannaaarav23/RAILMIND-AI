# Phase 7: React + TypeScript dashboard

## Scope

Phase 7 adds a responsive, read-only React + TypeScript + Vite dashboard in `frontend/`. It consumes the existing FastAPI endpoints through Vite's `/api` development proxy without modifying backend CORS settings, database schemas, or simulation behavior.

## Views implemented

- **Corridor & Network** (`GET /api/v1/network`): Schematic corridor diagram showing stations, single- and double-track links, segment distances/speeds, and the seeded synthetic timetable.
- **Simulation** (`GET /api/v1/simulation/demo`): Baseline train runs, scheduled vs simulated times, running durations, schedule deviations, a service-filterable event timeline, and modeling assumptions.
- **Disruptions** (`GET /api/v1/disruptions/demo`): Scenario selector for the 20-minute `SVC-001` departure delay and `SEG-A-B` closure, per-service impact cards, baseline-to-disrupted route/arrival comparisons, and event traces.
- **Synthetic Inspection** (`GET /api/v1/inspection/demo`): Sample provenance, detector ID, heuristic scores, and a coordinate-frame diagram plotting returned bounding-box geometry only (explicitly noted as metadata-only, with no invented pixel imagery).
- **Analytics** (`GET /api/v1/analytics/demo`): Synthetic KPI summary cards, 5-minute punctuality breakdown, baseline event-type distribution, reconciled disruption aggregates, and limitations.
- **Copilot** (`GET /api/v1/copilot/demo?question=...`): Bounded question input (3–200 characters) with sample prompts, `answered` / `intent` status badges, supporting evidence, data scope, and limitations.

## Safety and UX boundaries

- Persistent banner and badges mark all records as **synthetic** and all outputs as **educational simulation only**, not operational advice.
- Every resource view handles loading, API error, and retry states cleanly.
- No train-control actions, external LLM calls, Docker files, or database changes are included.

## Running and building

1. Ensure the FastAPI backend is running at `http://127.0.0.1:8000`.
2. From `frontend/`, run:

~~~powershell
npm install
npm run dev
~~~

3. Verify TypeScript types and the Vite production bundle from `frontend/`:

~~~powershell
npm run build
~~~
