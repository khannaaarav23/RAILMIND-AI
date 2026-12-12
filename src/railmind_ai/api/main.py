"""FastAPI application entry point."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from railmind_ai.api.routes.analytics import router as analytics_router
from railmind_ai.api.routes.auth import admin_router
from railmind_ai.api.routes.auth import router as auth_router
from railmind_ai.api.routes.catalog import router as catalog_router
from railmind_ai.api.routes.copilot import router as copilot_router
from railmind_ai.api.routes.disruptions import router as disruptions_router
from railmind_ai.api.routes.inspection import router as inspection_router
from railmind_ai.api.routes.network import router as network_router
from railmind_ai.api.routes.simulation import router as simulation_router

app = FastAPI(
    title="RAILMIND AI API",
    description="A synthetic railway simulation and decision-support showcase.",
    version="0.2.0",
)

app.include_router(network_router)
app.include_router(catalog_router)
app.include_router(simulation_router)
app.include_router(disruptions_router)
app.include_router(inspection_router)
app.include_router(analytics_router)
app.include_router(copilot_router)
app.include_router(auth_router)
app.include_router(admin_router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Report that the API process is responding."""
    return {"status": "ok", "service": "railmind-ai-api"}


# In the production container, serve the built Vite site and API from one origin.
# Local development keeps using Vite's dev server and /api proxy.
frontend_dist = Path.cwd() / "frontend" / "dist"
if not frontend_dist.is_dir():
    # When running directly from the source tree, resolve from this module.
    # In the container the package is installed under site-packages while the
    # built frontend lives under the application's /app working directory.
    frontend_dist = Path(__file__).resolve().parents[3] / "frontend" / "dist"
if frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
