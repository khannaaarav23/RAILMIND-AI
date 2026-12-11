"""Typed API response for the bounded demo copilot."""

from typing import Literal

from pydantic import BaseModel


class CopilotDemoResponse(BaseModel):
    """An answer grounded in approved synthetic demo results."""

    question: str
    answered: bool
    intent: Literal[
        "service_count",
        "punctuality",
        "delay_propagation",
        "segment_closure",
        "unsupported",
    ]
    answer: str
    evidence: list[str]
    data_scope: str
    limitations: list[str]
