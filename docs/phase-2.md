# Phase 2: network and persistence

## Scope

Phase 2 adds a small, fictional four-station corridor, three track segments, two scheduled services, a MySQL schema, Alembic migration, repeatable seed command, and a read-only network API response.

The timetable uses minutes after midnight. Track segments represent physical links; a bidirectional flag lets later simulation code traverse a link in both directions. All values are synthetic.

## Local setup

Docker is optional. Start the local MySQL80 service in Windows Services, then connect to your local MySQL instance from Workbench as an administrator. Create the railmind database and a local railmind user, as shown in the README. In the VS Code terminal, install dependencies and make sure .env contains the local database password:

~~~powershell
uv pip install --python .\.venv\Scripts\python.exe -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m railmind_ai.persistence.seed
~~~

If .env already exists, keep it and update its DB_* values rather than replacing it. Never put the password in source code or commit .env.

Open <http://127.0.0.1:8000/api/v1/network> while the API is running to view the seeded corridor.

## Verification status

Automated tests use an in-memory SQLite database to check model creation, constraints, repeatable seeding, and the API response. The local MySQL migration, seed, and API connection were verified. The network response contains four stations, three track segments, and two train services.
