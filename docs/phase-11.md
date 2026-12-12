# Phase 11 — Nationwide catalogue and theme polish

## Scope

Replace the 59-station browse-only snapshot with every usable station, train, and stop record in the bundled public source snapshot. The directory is searchable and paginated; clicking a station or train opens its stored details. Train cards display the train number directly. The administrator can export the static timetable to CSV. The dashboard and sign-in screen offer a saved light/dark theme preference.

The national dataset remains a static public timetable catalogue. It is separate from the 21-service simulation subset. Do not claim that the source represents every Indian station or every currently operating train, and do not imply its import date is a timetable-validity date. No live running status is included.

## Current snapshot

- 8,990 station records
- 4,995 usable train schedules
- 380,034 stop rows
- 9,984 inferred graph links
- 21 selected simulation examples

The source is [DataMeet's CC0 Indian Railways repository](https://github.com/datameet/railways). Station and map links are drawn from timetable sequences and supplied coordinates; graph geometry, distance, track count, speed, and direction are illustrative, not surveyed railway infrastructure. See [data/README.md](../data/README.md).

## Data and access boundaries

- Keep names, train numbers, public scheduled times, and available public station coordinates separate from simulated status and model assumptions.
- The full catalogue is searchable by signed-in accounts. The full CSV export is restricted to admins.
- Public signup creates viewer accounts. The editor/admin roles are local account roles, not railway-system permissions.
- The seed refresh replaces railway catalogue rows while preserving local user accounts.
- Do not use CRIS confidential material, internal services, credentials, or live railway systems.

## Verification

From the repository root:

~~~powershell
.\.venv\Scripts\ruff.exe check src tests migrations scripts
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m compileall -q src tests migrations scripts
~~~

From `frontend/`:

~~~powershell
npm run build
~~~

The backend suite, Ruff, compilation, and frontend build pass. Migration `0004_national_catalog` is applied and the full local snapshot is seeded: 8,990 stations, 9,984 links, 4,995 schedules, 380,034 stops, and 21 simulation examples. Existing user accounts were preserved. The remaining checkpoint is browser review of catalogue search, train/station details, admin CSV export, and both themes.
