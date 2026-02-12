"""Pydantic schemas for intellectual frameworks."""

import uuid
from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict


class CentralThesis(BaseModel):
    """Schema for central thesis."""
    statement: str
    confidence: float
    supporting_chapters: list[str]


class KeyArgument(BaseModel):
    """Schema for a key argument."""
    id: str
    claim: str
    evidence_summary: str
    strength: str  # "strong", "moderate", "weak"
    page_references: list[int]
    counterarguments: list[str]


class Heuristic(BaseModel):
    """Schema for a mental model or heuristic."""
    name: str
    description: str
    application: str


class PhilosophicalPositions(BaseModel):
    """Schema for philosophical positions."""
    epistemology: str | None = None
    ethics: str | None = None
    metaphysics: str | None = None
    political_philosophy: str | None = None


class WorldviewAssumption(BaseModel):
    """Schema for a worldview assumption."""
    assumption: str
    explicit: bool
    implications: str


class DerivativeIdea(BaseModel):
    """Schema for a derivative idea."""
    idea: str
    source: str


class Tension(BaseModel):
    """Schema for a tension or contradiction."""
    tension: str
    locations: list[str]


class KeyTerm(BaseModel):
    """Schema for key vocabulary."""
    term: str
    definition: str
    significance: str


class IntellectualLineage(BaseModel):
    """Schema for intellectual lineage."""
    influences: list[str] | None = None
    influenced_by: list[str] | None = None
    tradition: str | None = None


class FrameworkResponse(BaseModel):
    """Schema for intellectual framework response."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    book_id: uuid.UUID
    central_thesis: dict[str, Any]
    key_arguments: list[dict[str, Any]]
    heuristics: list[dict[str, Any]] | None
    philosophical_positions: dict[str, Any] | None
    worldview_assumptions: list[dict[str, Any]] | None
    unique_contributions: list[str] | None
    tensions_contradictions: list[dict[str, Any]] | None
    intellectual_lineage: dict[str, Any] | None
    key_vocabulary: list[dict[str, Any]] | None
    created_at: datetime


class FrameworkExtraction(BaseModel):
    """Schema for the full framework extraction result from LLM."""
    central_thesis: CentralThesis
    key_arguments: list[KeyArgument]
    heuristics: list[Heuristic] | None = None
    philosophical_positions: PhilosophicalPositions | None = None
    worldview_assumptions: list[WorldviewAssumption] | None = None
    unique_contributions: list[str] | None = None
    derivative_ideas: list[DerivativeIdea] | None = None
    tensions_contradictions: list[Tension] | None = None
    intellectual_lineage: IntellectualLineage | None = None
    strongest_counterarguments: list[str] | None = None
    key_vocabulary: list[KeyTerm] | None = None
