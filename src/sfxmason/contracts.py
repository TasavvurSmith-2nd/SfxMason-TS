"""Provider-neutral contracts for approved sound effects."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import StrEnum


class SoundCategory(StrEnum):
    FOLEY = "foley"
    ENVIRONMENT = "environment"
    IMPACT = "impact"
    CINEMATIC = "cinematic"


@dataclass(frozen=True, slots=True)
class SoundEvent:
    event_id: str
    scene_id: str
    category: SoundCategory
    description: str
    start_ms: int
    duration_ms: int | None = None
    intensity: float = 0.5
    approved: bool = False
    source_action_id: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.event_id, str) or not self.event_id.strip():
            raise ValueError("event_id is required")
        if not isinstance(self.scene_id, str) or not self.scene_id.strip():
            raise ValueError("scene_id is required")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("description is required")
        if not isinstance(self.category, SoundCategory):
            raise ValueError("category must be a SoundCategory")
        if type(self.start_ms) is not int or self.start_ms < 0:
            raise ValueError("start_ms must be a non-negative integer")
        if self.duration_ms is not None and (type(self.duration_ms) is not int or self.duration_ms <= 0):
            raise ValueError("duration_ms must be a positive integer when supplied")
        if isinstance(self.intensity, bool) or not isinstance(self.intensity, (int, float)) or not math.isfinite(self.intensity) or not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be a finite number between 0 and 1")
        if type(self.approved) is not bool:
            raise ValueError("approved must be boolean")
        if self.source_action_id is not None and (not isinstance(self.source_action_id, str) or not self.source_action_id.strip()):
            raise ValueError("source_action_id must be a non-empty string when supplied")

    def require_approval(self) -> None:
        """Prevent generation of sounds not approved by the Director."""
        if not self.approved:
            raise PermissionError(f"Sound event {self.event_id!r} is not Director-approved")


@dataclass(frozen=True, slots=True)
class SoundPackage:
    scene_id: str
    events: tuple[SoundEvent, ...] = field(default_factory=tuple)
    timeline_id: str = "scene-ms-v1"

    def __post_init__(self) -> None:
        if not isinstance(self.scene_id, str) or not self.scene_id.strip():
            raise ValueError("scene_id is required")
        if not isinstance(self.timeline_id, str) or not self.timeline_id.strip():
            raise ValueError("timeline_id is required")
        if not isinstance(self.events, tuple) or any(not isinstance(event, SoundEvent) for event in self.events):
            raise ValueError("events must be a tuple of SoundEvent values")
        if any(event.scene_id != self.scene_id for event in self.events):
            raise ValueError("all events must belong to the package scene")
        ids = [event.event_id for event in self.events]
        if len(ids) != len(set(ids)):
            raise ValueError("event_id values must be unique within a package")

    def approved_events(self) -> tuple[SoundEvent, ...]:
        return tuple(event for event in self.events if event.approved)
