# RAILMIND AI

**A personal railway timetable and simulation playground built with Python.**

RAILMIND AI includes a searchable, nationwide public station and timetable catalogue. The current imported DataMeet snapshot contains **8,990 station records, 4,995 usable train schedules, and 380,034 stop rows**. These are the usable records present in that source snapshot, not a guarantee that every Indian station or currently operating train is represented. Timetable validity dates are not supplied consistently, and the project never reads live running status.

> **Safety boundary:** This personal portfolio project is not connected to railway operations and must not be used for dispatch, signalling, maintenance, or other safety-critical work. Never use confidential CRIS code, documents, datasets, credentials, or internal systems.

## What is in the project

- React dashboard with a national station map, searchable/paginated train directory, clickable station and train detail views, and persistent light/dark themes.
- 8,990 public station records and 4,995 usable source schedules in the imported snapshot, including searchable train numbers and 380,034 stop rows. A 21-service subset remains enabled for the bounded simulation examples.
- Deterministic SimPy movement and what-if delay/closure scenarios on illustrative timetable-derived links; these are not a railway infrastructure model.
- A Track Inspection gallery with six real public rail-surface photographs and their dataset-supplied labels, plus synthetic analytics and a bounded read-only copilot.
- Sign-up and sign-in with Argon2 password hashes and two roles: viewer and admin.
- Viewers can browse; admins can run temporary what-if simulations, manage account roles, and export public timetable/network JSON or CSV. Public signups always begin as viewers, and no account can change the stored timetable or control railway systems.
- A railway-zone explorer summarizes zone labels found in the imported snapshot; selecting a zone opens its searchable station list, station profiles, paged stopping-train schedules, and full stored train stop timetables. Missing or unmatched labels remain visible as coverage gaps.
- Station geography keeps coordinate proportions and starts with station points only; illustrative timetable links can be toggled on when useful.
- A Sustainability & Resilience page presents dated Indian Railways energy/electrification benchmarks, an assumption-based energy calculator, and disruption comparisons from the existing simulation subset. Public annual figures and modeled results are clearly separated; no live operations or train-specific emissions are inferred.

## Stack

Python 3.11+, FastAPI, SQLAlchemy, Alembic, MySQL for local development, PostgreSQL for hosted deployment, SimPy, NetworkX, Pandas, NumPy, React, TypeScript, and Vite. `pwdlib` with Argon2 hashes passwords; PyJWT signs short-lived access tokens.

## Local setup (Windows, MySQL Workbench, no Docker required)

### 1. Start MySQL and prepare the project database

Start the MySQL Server service in Windows Services. In MySQL Workbench, create a local database and user if you have not already done so. Keep the database password private; do not put real credentials in `.env.example`.

### 2. Install the Python packages and create local settings

From the repository root in VS Code PowerShell:

~~~powershell
if (-not (Test-Path .\.venv)) { uv venv --python 3.14 }
uv pip install --python .\.venv\Scripts\python.exe -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
~~~

Edit `.env` with your local MySQL password. If it does not already contain a random `AUTH_SECRET_KEY`, generate one and replace the placeholder without displaying the value:

~~~powershell
.\.venv\Scripts\python.exe -c "from pathlib import Path; import secrets; p=Path('.env'); text=p.read_text() if p.exists() else ''; lines=[line for line in text.splitlines() if not line.startswith('AUTH_SECRET_KEY=')]; lines.append('AUTH_SECRET_KEY=' + secrets.token_urlsafe(48)); p.write_text('\n'.join(lines) + '\n', encoding='utf-8')"
~~~

Never paste the key into chat or commit `.env`.

### 3. Build (or refresh) the national snapshot, then upgrade and seed

The compressed national snapshot is included in the repository. To refresh it from the public source, run:

~~~powershell
.\.venv\Scripts\python.exe scripts\build_public_snapshot.py
~~~

The first run downloads the public DataMeet source files into an ignored local cache (about 98 MB). It writes a compressed snapshot to `data/public_railway_national_snapshot.json.gz` (about 7 MB). The app uses only public data and the source's CC0 license; do not add internal or confidential CRIS material.

~~~powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m railmind_ai.persistence.seed
~~~

The seed replaces railway catalogue rows while preserving local user accounts. It loads all usable station, train, stop, and inferred-link records; only the designated simulation subset is active for what-if runs. `data/public_railway_snapshot.json` remains a small fixture for unit tests.

### 4. Create the first administrator

~~~powershell
.\.venv\Scripts\python.exe -m railmind_ai.auth.bootstrap_admin
~~~

Enter your admin email and display name. The password is requested without echoing it. Afterward, start the API and dashboard, then sign in with this account. New signups are viewers; admins can change roles and export the public snapshot in **Admin Console**. The only account roles are **Admin** and **Viewer**. Admins can run temporary model scenarios, but cannot edit timetable records or control railway systems.

### 5. Start the API

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn railmind_ai.api.main:app --reload
~~~

`http://127.0.0.1:8000/health` checks the API. Data endpoints require a signed-in account; open the dashboard to sign in. API documentation remains at `http://127.0.0.1:8000/docs`.

### 6. Start the dashboard

Open a second VS Code terminal:

~~~powershell
Set-Location .\frontend
npm ci
npm run dev
~~~

Open the Vite address, usually `http://localhost:5173`. Keep both terminals open. The frontend sends the access token in the Authorization header; the token is stored for the current browser session and expires after eight hours by default.

## Timetable provenance

The production catalogue uses the usable station and timetable-stop records from [DataMeet's CC0 Indian Railways dataset](https://github.com/datameet/railways). The snapshot records its import date, but the source does not provide reliable record-level schedule-validity dates. The 20171/20172 portfolio examples are retained from the earlier separately linked public timetable snapshot when absent from DataMeet. See [data/README.md](data/README.md) for precise coverage and model limitations. No real-time running status is requested or shown.

## Track Inspection image gallery

The Track Inspection tab displays six real photographs selected from the test split of the public [RSD-YOLO rail-surface-defect dataset](https://github.com/camellia6497/RSD-YOLO-Dataset), with the source dataset's annotation boxes. The maintainers describe the images as reorganized public Roboflow imagery and report CC BY 4.0 license metadata. Attribution, source filenames, and the limits of this sample are documented in [docs/public-inspection-data.md](docs/public-inspection-data.md).

These are reference annotations, **not RAILMIND AI model predictions**. The photos are not verified as Indian Railways locations and must not be used for real inspection or maintenance decisions. The API's original generated inspection endpoint remains available for backend learning examples; it is not the source for this gallery.

OpenCV and Ultralytics remain optional for future image-processing experiments:

~~~powershell
uv pip install --python .\.venv\Scripts\python.exe -e ".[vision]"
uv pip install --python .\.venv\Scripts\python.exe -e ".[yolo]"
~~~

## Sustainability benchmark provenance

The Sustainability & Resilience page uses system-level values from the [Indian Railways Annual Report & Accounts 2024–25](https://rb.indianrailways.gov.in/public/cms/pdf/reports/Indian_Railways_Annual_Statistical_Statements%2C_2024-25_%28Bilingual%29/Indian_Railways_Annual_Report_%26_Accounts%2C_2024-25_%28English%29/2026/06/1782386716259INDIAN_RAILWAYS_ANNUAL_REPORT__ACCOUNTS%2C_2024-25_%28ENGLISH%29_%281%29.pdf): 97.24% broad-gauge electrification (65,510 route-km, excluding Konkan Railway), 571 MW commissioned solar capacity, 103.4 MW commissioned wind capacity, and specific energy consumption by service category for FY 2023–24 and FY 2024–25. The calculator applies those annual system averages to a user-entered gross mass and distance; it is an educational energy estimate, not telemetry or a carbon estimate.

## Public deployment

The root `Dockerfile` packages the Vite dashboard and FastAPI into one web service. [docs/deployment-free.md](docs/deployment-free.md) describes a zero-cost Render + Neon deployment, including environment secrets, first-start migrations and seeding, one-time admin bootstrap, health checks, free-tier limits, and the generated public URL. No secrets are stored in the repository.

## Checks

~~~powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check src tests migrations scripts
.\.venv\Scripts\python.exe -m compileall -q src tests migrations scripts
Set-Location .\frontend
npm run build
~~~

## Repository map

~~~text
src/railmind_ai/api/        FastAPI application, account endpoints, and protected routes
src/railmind_ai/auth/       Password hashing, signed tokens, and first-admin setup
src/railmind_ai/simulation/ Network routing and deterministic SimPy movement
src/railmind_ai/disruptions/ Delay and closure comparisons
src/railmind_ai/inspection/ Synthetic detector and optional OpenCV decoding
src/railmind_ai/analytics/  Simulation and disruption metrics
src/railmind_ai/persistence/Database models, migration-backed seed command
frontend/                   React + TypeScript dashboard and sign-in screens
frontend/public/images/     Separate original railway login photo and dashboard hero
frontend/public/inspection/ Six attributed public rail-surface photos
migrations/                 Alembic schema history
data/                       Public data provenance; no CRIS material
docs/                       Architecture, phases, setup notes, and data policy
tests/                      Automated checks
~~~

See [docs/architecture.md](docs/architecture.md), [docs/roadmap.md](docs/roadmap.md), [docs/phase-9.md](docs/phase-9.md), [docs/public-inspection-data.md](docs/public-inspection-data.md), and [docs/data-policy.md](docs/data-policy.md).
