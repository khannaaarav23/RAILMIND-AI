# Phase 10 — Network explorer and admin analytics

Phase 10 expands the local portfolio dashboard from a five-station example to a compact, dated public timetable study network with **59 stations, 24 scheduled services, and 103 model links**. It remains read-only for timetable data and has no live running-status integration.

## Public-data approach

- The curated DataMeet snapshot was captured 10 Sep 2026; the two extra 20171/20172 schedules have a separate 11 Dec 2026 snapshot date.
- Public station coordinates, zones, former codes, service type, published endpoints, stops, and source links are exposed by the network endpoint.
- Long-distance services are represented as route slices through the study network; the full published endpoints remain visible and is_partial_route marks each slice.
- Track-link lengths, speed caps, and capacities are illustrative values derived/selected for simulation, not infrastructure records.
- No live positions, passenger/PNR data, confidential CRIS information, or internal systems are used.

See [data/README.md](../data/README.md) for sources, snapshot dates, license note, and transformation scope.

## Dashboard changes

- Geographic interactive map and searchable station directory. Selecting a station shows its public metadata, adjacent model links, and timetable services.
- Searchable train cards. Selecting a train shows the route slice, published origin/destination, stop times, static snapshot date, and source link.
- Editor what-if controls can select any of the seeded services and model links.
- Analytics adds service-category composition, most-served stations, scheduled departure-hour profile, and a baseline/disrupted deviation comparison.
- Copilot supports questions about train numbers, station names/codes, network totals, timetable dates/sources, and the existing fixed simulation scenarios.
- Admin Console includes network/account summary counts, role filtering/search, account refresh, and JSON/CSV exports of public network/schedule fields only.

## Local upgrade

From the repository root in VS Code PowerShell:

~~~powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m railmind_ai.persistence.seed
~~~

Restart the FastAPI process, refresh the frontend, and open the **Corridor & Network**, **Analytics**, **Copilot**, and (for admins) **Admin Console** tabs.

## Verification

- Snapshot builder enforces the minimum 50 stations and 20 schedules, and emits the current committed 59/24 snapshot.
- Backend tests (26 passed), Ruff, Python compilation, and npm run build from frontend/ pass.
- Migration 0003 is applied and the local MySQL seed now contains 59 stations, 103 model links, and 24 services.
- Sign-in and browser review remain the final visual checkpoint.
