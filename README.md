# RAILMIND AI

**A railway digital twin and decision-support showcase built with Python.**

RAILMIND AI is an independent portfolio project. It models a small fictional railway network, simulates train movement, explores disruption scenarios, demonstrates synthetic track-image inspection, and summarizes controlled simulation data in a dashboard and read-only copilot.

> **Safety boundary:** This is an educational simulation, not an operational railway tool. It must not be used for dispatch, signalling, maintenance decisions, or other safety-critical work. Use synthetic data by default and public data only when its source and license are documented.

## Current status

Phases 1–7 are implemented and reviewed: project architecture, seeded synthetic corridor, train simulation, disruption propagation, synthetic track inspection, analytics, a bounded copilot, and a React dashboard. Phase 8 covers the final reproducibility and portfolio release review.

## Technology

- Python 3.11+
- FastAPI and Pydantic for the API and request/response contracts
- MySQL with SQLAlchemy, Alembic, and MySQL Connector/Python for persistence
- Pandas and NumPy for analysis
- A rule-based, evidence-returning copilot prototype over controlled demo results
- SimPy and NetworkX for discrete-event simulation and railway topology
- OpenCV and Ultralytics YOLO as optional computer-vision tools
- React with TypeScript and Vite for the dashboard
- Pytest and Ruff for checks

## Run with MySQL Workbench (Windows)

Docker is not required. This setup uses the MySQL Server and MySQL Workbench installed on your computer.

### 1. Start MySQL Server

Open Services from the Windows Start menu, find MySQL80, and choose Start if it is stopped. Open MySQL Workbench and connect to the local MySQL instance using your local MySQL administrator account.

### 2. Create the project database and user

In Workbench, open a SQL tab connected as the administrator and run the following. Replace the example password with a new password for this local project. Do not share it.

~~~sql
CREATE DATABASE IF NOT EXISTS railmind
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'railmind'@'localhost'
    IDENTIFIED BY 'replace_with_your_local_password';

GRANT ALL PRIVILEGES ON railmind.* TO 'railmind'@'localhost';
~~~

### 3. Set up the Python environment

Open the RAILMIND-AI folder in VS Code and choose Terminal → New Terminal. Run:

~~~powershell
if (-not (Test-Path .\.venv)) { uv venv --python 3.14 }
uv pip install --python .\.venv\Scripts\python.exe -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
~~~

Open the .env file in VS Code. Set DB_PASSWORD to the same local project password used in the SQL above. Save the file. Keep .env private; it is excluded from Git.

### 4. Create tables and load the fictional corridor

~~~powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m railmind_ai.persistence.seed
~~~

### 5. Start the API

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn railmind_ai.api.main:app --reload
~~~

Open <http://127.0.0.1:8000/health> for the health response, <http://127.0.0.1:8000/docs> for the API page, <http://127.0.0.1:8000/api/v1/network> for the seeded corridor, <http://127.0.0.1:8000/api/v1/simulation/demo> for train movement, <http://127.0.0.1:8000/api/v1/disruptions/demo> for delay and closure comparisons, <http://127.0.0.1:8000/api/v1/inspection/demo> for generated inspection samples, and <http://127.0.0.1:8000/api/v1/analytics/demo> for KPIs. Try the copilot at <http://127.0.0.1:8000/api/v1/copilot/demo?question=Which%20service%20is%20most%20delayed>.

### 6. Start the dashboard

Leave the API running in its terminal. Open a second VS Code terminal and run:

~~~powershell
Set-Location .\frontend
npm install
npm run dev
~~~

Open the local address printed by Vite, usually <http://localhost:5173>. The dashboard reads the API through the `/api` development proxy. Keep both terminals open while using it.

The optional compose.yaml can run a MySQL container in other environments. You do not need it for the local Workbench setup above.

## Optional computer-vision dependencies

The synthetic inspection endpoint runs with the normal project dependencies. Install OpenCV only when you want to decode local or explicitly permitted public images:

~~~powershell
uv pip install --python .\.venv\Scripts\python.exe -e ".[vision]"
~~~

Ultralytics is a separate, larger optional install for later model experiments:

~~~powershell
uv pip install --python .\.venv\Scripts\python.exe -e ".[yolo]"
~~~

For GPU use, choose the PyTorch build that matches the machine and CUDA setup before installing Ultralytics. See the [Ultralytics installation guide](https://docs.ultralytics.com/quickstart/).

## Checks (Windows PowerShell)

~~~powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check src tests migrations
Set-Location .\frontend
npm run build
~~~

## Repository map

~~~text
docs/                       Scope, architecture, roadmap, phase guides, and data policy
migrations/                 Alembic schema history
src/railmind_ai/api/        FastAPI application and routes
src/railmind_ai/core/       Shared configuration and application concerns
src/railmind_ai/simulation/ Network routing and deterministic SimPy movement
src/railmind_ai/disruptions/ Delay and closure scenarios with impact comparisons
src/railmind_ai/inspection/ Synthetic detector and optional OpenCV image decoder
src/railmind_ai/copilot/    Bounded, read-only assistant with evidence responses
src/railmind_ai/analytics/  Simulation and disruption metrics for the future dashboard
src/railmind_ai/persistence/Database models, session, and seed command
src/railmind_ai/schemas/    API and domain data contracts
frontend/                   Read-only React + TypeScript dashboard
data/                       Public or synthetic data only
models/                     Locally stored model weights; not committed
tests/                      Automated checks
~~~

See [docs/architecture.md](docs/architecture.md), [docs/roadmap.md](docs/roadmap.md), [docs/phase-2.md](docs/phase-2.md), [docs/phase-3.md](docs/phase-3.md), [docs/phase-4.md](docs/phase-4.md), [docs/phase-5.md](docs/phase-5.md), [docs/phase-6.md](docs/phase-6.md), [docs/phase-7.md](docs/phase-7.md), [docs/phase-8.md](docs/phase-8.md), and [docs/data-policy.md](docs/data-policy.md) for the working design and release checklist.
