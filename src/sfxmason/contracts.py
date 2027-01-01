"""Provider-neutral contracts for approved sound effects."""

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
        if not self.event_id.strip() or not self.scene_id.strip():
            raise ValueError("event_id and scene_id are required")
        if not self.description.strip():
            raise ValueError("description is required")
        if self.start_ms < 0:
            raise ValueError("start_ms cannot be negative")
        if self.duration_ms is not None and self.duration_ms <= 0:
            raise ValueError("duration_ms must be positive when supplied")
        if not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0 and 1")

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
        if not self.scene_id.strip():
            raise ValueError("scene_id is required")
        if any(event.scene_id != self.scene_id for event in self.events):
            raise ValueError("all events must belong to the package scene")
        ids = [event.event_id for event in self.events]
        if len(ids) != len(set(ids)):
            raise ValueError("event_id values must be unique within a package")

    def approved_events(self) -> tuple[SoundEvent, ...]:
        return tuple(event for event in self.events if event.approved)
