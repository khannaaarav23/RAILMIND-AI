"""FastAPI application entry point."""

from fastapi import FastAPI

from railmind_ai.api.routes.analytics import router as analytics_router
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
app.include_router(simulation_router)
app.include_router(disruptions_router)
app.include_router(inspection_router)
app.include_router(analytics_router)
app.include_router(copilot_router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Report that the API process is responding."""
    return {"status": "ok", "service": "railmind-ai-api"}
