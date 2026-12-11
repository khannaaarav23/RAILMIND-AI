# Phase 1: scope and architecture

## Goal

Create a clean, reproducible foundation for RAILMIND AI before implementing railway behavior or AI features.

## Included

- Project scope, boundaries, architecture, module responsibilities, data policy, and phased roadmap.
- Python package layout and FastAPI health endpoint.
- Dependency groups for core development and optional computer vision.
- Local environment and MySQL setup instructions.

## Deferred

Network schema, actual simulation, disruption rules, model inference, copilot behavior, dashboard, and deployment are later phases. The package directories are placeholders until their phase begins.

## Acceptance checks

- [x] Install in a fresh Python 3.11+ virtual environment.
- [x] Exercise the API health endpoint and receive {"status":"ok","service":"railmind-ai-api"}.
- [x] Run the automated checks.
- [x] Confirm no confidential data or real credentials are present.
