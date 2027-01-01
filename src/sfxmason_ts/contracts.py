"""Director-approved SFX event contracts; no sound renderer is implied."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class SoundEvent:
    event_id: str
    scene_id: str
    description: str
    category: str
    start_ms: int
    approved: bool
    duration_ms: Optional[int] = None
    intensity: float = 0.5
    material: Optional[str] = None
    environment: Optional[str] = None
    perspective: Optional[str] = None
    tolerance_ms: int = 100
    variation_seed: Optional[int] = None

    def __post_init__(self) -> None:
        if not self.event_id.strip() or not self.scene_id.strip():
            raise ValueError("event_id and scene_id are required")
        if not self.description.strip() or not self.category.strip():
            raise ValueError("description and category are required")
        if not self.approved:
            raise ValueError("only Director-approved sound events may enter generation")
        if self.start_ms < 0:
            raise ValueError("start_ms cannot be negative")
        if self.duration_ms is not None and self.duration_ms <= 0:
            raise ValueError("duration_ms must be positive when supplied")
        if not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0.0 and 1.0")
        if self.tolerance_ms < 0:
            raise ValueError("tolerance_ms cannot be negative")


@dataclass(frozen=True)
class AssetProvenance:
    asset_id: str
    acquisition_route: str  # original_generation, procedural, approved_external
    source: str
    license_or_permission: str
    attribution: Optional[str] = None
    content_sha256: Optional[str] = None

    def __post_init__(self) -> None:
        if self.acquisition_route not in (
            "original_generation", "procedural", "approved_external"
        ):
            raise ValueError("unsupported acquisition_route")
        if not self.asset_id.strip() or not self.source.strip():
            raise ValueError("asset_id and source are required")
        if not self.license_or_permission.strip():
            raise ValueError("rights/permission evidence is required")
