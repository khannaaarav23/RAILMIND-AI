# Phase 9 — Public timetable, dashboard, and accounts

## Scope

This phase upgrades the personal dashboard while preserving a clear boundary between published scheduled times and simulated outcomes. It does not add live train position/status, rail operations connectivity, or timetable editing.

## Public timetable snapshot

The seed uses public timetable identity and stop timing for Vande Bharat services 20171/20172 on the Hazrat Nizamuddin–Rani Kamalapati corridor. It records a source link and snapshot date for each service. See [data/README.md](../data/README.md) for provenance and source limitations.

| Train | Direction | Scheduled departure | Scheduled arrival |
| --- | --- | --- | --- |
| 20171 | Rani Kamalapati → Hazrat Nizamuddin | 05:40 | 13:16 |
| 20172 | Hazrat Nizamuddin → Rani Kamalapati | 14:40 | 22:16 |

Intermediate scheduled arrivals/departures are included in the dashboard. The frontend and API label these as a static schedule snapshot, not live status. Shared link lengths, speed caps, and capacity values used by the simulator are explicitly modeling assumptions; they must not be read as surveyed infrastructure data.

## Dashboard

- The React dashboard has a locally generated, unbranded railway banner, refreshed colors/cards, and responsive timetable and corridor views.
- Analytics includes a schedule-deviation bar display, punctuality donut, KPI cards, and disruption summaries.
- The timetable view links to its schedule source and shows the captured date.
- Simulated timeline and what-if outputs are labeled as model results.

## Accounts and permissions

- Passwords use Argon2 hashes; short-lived JWT bearer tokens are required for account and project-data endpoints.
- Public signup can create viewer accounts only.
- Viewers can inspect the timetable and fixed runs.
- Editors and admins can submit bounded, temporary delay/segment-closure scenarios. A scenario runs in memory; it does not write timetable data.
- Admins can change account roles. The server blocks removal of the last active admin.
- Editors and admins cannot change published timetable records or control railway systems.

The first local administrator must be created with `python -m railmind_ai.auth.bootstrap_admin` after configuring the local signing secret and migrating the database.

## Verification checklist

- [x] `python -m pytest` — 26 passed.
- [x] `ruff check src tests migrations` — passed.
- [x] `python -m compileall -q src tests migrations` — passed.
- [x] `npm run build` from `frontend/` — passed.
- [ ] Confirm migration `0002_timetable_auth` is recorded in the local database, reseed, create the first admin, and review sign-in, the timetable, charts, editor what-if, and admin role management in the browser.

This remains an educational project. It has no live status feed and is not for dispatch, signalling, maintenance, or safety decisions.
