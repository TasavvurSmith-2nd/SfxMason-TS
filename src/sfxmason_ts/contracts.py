"""Director-approved SFX event contracts; no sound renderer is implied."""

from __future__ import annotations

from dataclasses import dataclass
import re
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
        for name in ("event_id", "scene_id", "description", "category"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        if self.approved is not True:
            raise ValueError("only Director-approved sound events may enter generation")
        if not isinstance(self.start_ms, int) or self.start_ms < 0:
            raise ValueError("start_ms must be a non-negative integer")
        if self.duration_ms is not None and (
            not isinstance(self.duration_ms, int) or self.duration_ms <= 0
        ):
            raise ValueError("duration_ms must be a positive integer when supplied")
        if not isinstance(self.intensity, (int, float)) or not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0.0 and 1.0")
        if not isinstance(self.tolerance_ms, int) or self.tolerance_ms < 0:
            raise ValueError("tolerance_ms must be a non-negative integer")
        if self.variation_seed is not None and not isinstance(self.variation_seed, int):
            raise ValueError("variation_seed must be an integer when supplied")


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
        for name in ("asset_id", "source", "license_or_permission"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} and rights/permission evidence are required")
        if self.content_sha256 is not None and not re.fullmatch(
            r"[0-9a-fA-F]{64}", self.content_sha256
        ):
            raise ValueError("content_sha256 must be a 64-character hexadecimal SHA-256 digest")
        if self.attribution is not None and not self.attribution.strip():
            raise ValueError("attribution must be omitted or contain non-empty text")
