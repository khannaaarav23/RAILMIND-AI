# RAILMIND AI Frontend

Read-only React + TypeScript + Vite dashboard for the RAILMIND AI synthetic railway showcase.

## Scope and safety

- Displays only fictional synthetic corridor data, deterministic simulation runs, and bounded copilot answers from the FastAPI backend.
- Educational showcase only — not connected to live railway operations, train control, or CRIS internal systems.
- Uses Vite's development proxy (`/api` → `http://127.0.0.1:8000`) so browser requests work locally without changing backend CORS configuration.

## Setup and run (Windows PowerShell)

Start the FastAPI backend from the repository root first (see the root [README](../README.md)):

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn railmind_ai.api.main:app --reload
~~~

Then, in a second terminal inside `frontend/`:

~~~powershell
npm install
npm run dev
~~~

Open the Vite URL printed in the terminal (default <http://127.0.0.1:5173>).

## Production build

~~~powershell
npm run build
~~~

This runs `tsc --noEmit` followed by `vite build` and writes static assets to `frontend/dist/`.
