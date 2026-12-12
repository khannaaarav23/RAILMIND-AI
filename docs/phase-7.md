# Phase 7: React + TypeScript dashboard

> **Current dashboard:** The app now uses Admin and Viewer accounts, a dated public timetable snapshot, a home-only railway banner, and a public labelled photo gallery. Simulation and analytics remain modeled; photo labels are source annotations, not model predictions.

## Scope

Phase 7 added a responsive React + TypeScript + Vite dashboard in `frontend/`. It consumes FastAPI through Vite's `/api` development proxy.

## Views implemented

- **Corridor & Network** (`GET /api/v1/network`): Schematic corridor diagram showing stations, single- and double-track links, segment distances/speeds, and the seeded synthetic timetable.
- **Simulation** (`GET /api/v1/simulation/demo`): Baseline train runs, scheduled vs simulated times, running durations, schedule deviations, a service-filterable event timeline, and modeling assumptions.
- **Disruptions** (`GET /api/v1/disruptions/demo`): Scenario selector for the 20-minute `SVC-001` departure delay and `SEG-A-B` closure, per-service impact cards, baseline-to-disrupted route/arrival comparisons, and event traces.
- **Track Inspection**: The frontend shows six real public track photographs and source-supplied defect boxes. The gallery has no RAILMIND inference; it does not use the legacy synthetic inspection endpoint below.
- **Analytics** (`GET /api/v1/analytics/demo`): Synthetic KPI summary cards, 5-minute punctuality breakdown, baseline event-type distribution, reconciled disruption aggregates, and limitations.
- **Copilot** (`GET /api/v1/copilot/demo?question=...`): Bounded question input (3–200 characters) with sample prompts, `answered` / `intent` status badges, supporting evidence, data scope, and limitations.

## Safety and UX boundaries

- Persistent banner and badges distinguish the **public timetable snapshot** from **educational simulation output**, not operational advice.
- Every resource view handles loading, API error, and retry states cleanly.
- Custom editor what-if runs are transient and do not write to the timetable; there are no train-control actions or live status feed.

## Current inspection gallery

The Track Inspection tab bundles six photograph/annotation pairs from the test split of the public RSD-YOLO dataset. Each sample retains its source file name and normalized annotation coordinates. Dataset attribution, reported license metadata, and scope limits are in [public-inspection-data.md](public-inspection-data.md). The samples are not verified as Indian Railways sites, and their annotations are not predictions from a trained RAILMIND AI model.

The protected `GET /api/v1/inspection/demo` route and its synthetic image patterns remain available as a separate backend example; they do not power the photo gallery.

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
