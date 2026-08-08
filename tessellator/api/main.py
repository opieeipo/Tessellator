"""FastAPI application.

Serves the web interface at http://localhost:5173 from http://localhost:8000.
Response text intended for a human reader is translated; machine-readable
identifiers and enum values are not.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from tessellator import __version__
from tessellator.config import ai_enabled, settings
from tessellator.i18n import _

app = FastAPI(title="Tessellator", version=__version__)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, object]:
    return {
        "status": "ok",
        "version": __version__,
        "materialize_mode": settings.materialize_mode,
        "strict_determinism": settings.strict_determinism,
        "ai_enabled": ai_enabled(),
        "message": _("Tessellator is running."),
    }


@app.get("/api/adapters")
def list_adapters() -> list[dict[str, object]]:
    """Enabled generators with version, coverage report, and determinism status."""
    raise NotImplementedError


@app.get("/api/runs")
def list_runs() -> list[dict[str, object]]:
    raise NotImplementedError


@app.post("/api/runs")
def create_run() -> dict[str, object]:
    """Start a build. Progress streams over /api/runs/{run_id}/events."""
    raise NotImplementedError


@app.get("/api/runs/{run_id}")
def get_run(run_id: str) -> dict[str, object]:
    raise NotImplementedError


@app.get("/api/runs/{run_id}/ese-ir")
def get_ese_ir(run_id: str) -> dict[str, object]:
    raise NotImplementedError
