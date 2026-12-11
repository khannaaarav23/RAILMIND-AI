# Phase 8: portfolio release review

## Project summary

RAILMIND AI is a read-only railway operations showcase backed by a fictional synthetic corridor. It demonstrates graph-based routing, deterministic train movement, disruption comparisons, synthetic image inspection metadata, dashboard-ready analytics, and a bounded copilot with evidence.

It is an educational project. It is not connected to CRIS or live railway systems and must not be used for dispatch, signalling, maintenance, or safety decisions.

## Five-minute demo walkthrough

1. **Corridor & Network:** Show four fictional stations, three track segments, their track counts, distances, and the two seeded services.
2. **Simulation:** Compare scheduled and simulated times, then show a service's event timeline and documented simplifications.
3. **Disruptions:** Select the 20-minute SVC-001 delay and explain the modeled 7.44-minute arrival change for SVC-002. Then show the SEG-A-B closure impact.
4. **Synthetic Inspection:** Show both generated samples, provenance, heuristic output, and limitations. Explain that the API returns metadata and a bounding box rather than a real track photograph.
5. **Analytics:** Show baseline service/event counts, schedule deviation, event counts, and disruption aggregates.
6. **Copilot:** Ask a supported question, inspect its evidence, then try an unsupported question to show the constrained response.

## Run locally on Windows

Follow the full MySQL and Python setup in the root [README](../README.md). After the database is seeded, start the API in a VS Code terminal from the repository root:

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn railmind_ai.api.main:app --reload
~~~

In a second terminal, start the dashboard:

~~~powershell
Set-Location .\frontend
npm install
npm run dev
~~~

Open the local URL printed by Vite, usually <http://localhost:5173>. Keep both terminals open. The Vite proxy forwards `/api` requests to the local FastAPI server.

## Verification commands

Run from the repository root:

~~~powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check src tests migrations
.\.venv\Scripts\python.exe -m compileall -q src tests migrations
Set-Location .\frontend
npm run build
~~~

## Data and repository review

- The corridor, timetable, disruption scenarios, and inspection patterns in the demo are synthetic.
- Do not add CRIS code, documents, screenshots, data, credentials, or internal system details.
- `.env` is local-only. The example configuration contains placeholders and must not contain real credentials.
- `.gitignore` excludes `.env`, virtual environments, `node_modules`, frontend build output, generated data, and model weights.
- Before publishing, inspect the staged changes and Git history for secrets and restricted data. Add only screenshots that show the synthetic demo and do not expose credentials or private information.

## Clean-checkout verification

A fresh local clone was created after the initial commit. Python dependency setup completed, all 23 tests passed, Ruff passed, and Python compilation completed. The frontend installed from `package-lock.json` with `npm ci` and `npm run build` passed. The frontend install reported zero known vulnerabilities.

## Release status

The initial local commits are in place, the dashboard and setup documentation are complete, and clean-checkout verification passed. Nothing has been pushed to GitHub. Final screenshot selection and any public GitHub release remain pending the user's choice.
