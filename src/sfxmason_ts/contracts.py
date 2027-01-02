"""Director-approved SFX events and library asset provenance contracts."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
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

    def __post_init__(self) -> None:
        for name in ("event_id", "scene_id", "description", "category"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        if self.approved is not True:
            raise ValueError("only Director-approved sound events may enter library selection")
        if isinstance(self.start_ms, bool) or not isinstance(self.start_ms, int) or self.start_ms < 0:
            raise ValueError("start_ms must be a non-negative integer")
        if self.duration_ms is not None and (isinstance(self.duration_ms, bool) or not isinstance(self.duration_ms, int) or self.duration_ms <= 0):
            raise ValueError("duration_ms must be a positive integer when supplied")
        if not isinstance(self.intensity, (int, float)) or not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0.0 and 1.0")
        if not isinstance(self.tolerance_ms, int) or self.tolerance_ms < 0:
            raise ValueError("tolerance_ms must be a non-negative integer")

@dataclass(frozen=True)
class AssetProvenance:
    asset_id: str
    acquisition_route: str
    source: str
    license_or_permission: str
    attribution: Optional[str] = None
    source_url: Optional[str] = None
    creator: Optional[str] = None
    license_url: Optional[str] = None
    downloaded_on: Optional[str] = None
    content_sha256: Optional[str] = None
    license_name: Optional[str] = None
    license_version: Optional[str] = None
    restrictions: Optional[str] = None
    non_commercial_exception_approved: bool = False

    def __post_init__(self) -> None:
        if self.acquisition_route not in ("user_provided", "approved_external"):
            raise ValueError("library assets must be user_provided or approved_external")
        for name in ("asset_id", "source", "license_or_permission"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} and rights/permission evidence are required")
        if self.content_sha256 is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", self.content_sha256):
            raise ValueError("content_sha256 must be a 64-character hexadecimal SHA-256 digest")
        for name in ("attribution", "source_url", "creator", "license_url", "downloaded_on",
                     "license_name", "license_version", "restrictions"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be omitted or contain non-empty text")
        if not isinstance(self.non_commercial_exception_approved, bool):
            raise ValueError("non_commercial_exception_approved must be a boolean")
        license_terms = (self.license_name or "").casefold()
        restriction_terms = (self.restrictions or "").casefold()
        permission_terms = self.license_or_permission.casefold()
        no_non_commercial_restriction = any(
            phrase in restriction_terms for phrase in (
                "no non-commercial restrictions", "no non commercial restrictions",
                "no noncommercial restrictions",
            )
        )
        non_commercial = (
            "non-commercial" in license_terms or "non commercial" in license_terms
            or "noncommercial" in license_terms
            or bool(self.license_name and re.search(r"\bnc\b", self.license_name, flags=re.IGNORECASE))
            or (not no_non_commercial_restriction and (
                "non-commercial" in restriction_terms or "non commercial" in restriction_terms
                or "noncommercial" in restriction_terms
            ))
            or "non-commercial use only" in permission_terms
            or "non commercial use only" in permission_terms
            or "noncommercial use only" in permission_terms
            or bool(re.search(r"\bcc\s*by-nc\b", self.license_or_permission, flags=re.IGNORECASE))
        )
        if non_commercial and not self.non_commercial_exception_approved:
            raise ValueError("non-commercial-only licences require explicit exception approval")
        if self.acquisition_route == "approved_external":
            required = (
                self.source_url, self.creator, self.license_name, self.license_version,
                self.license_url, self.downloaded_on, self.attribution, self.restrictions,
            )
            if any(value is None for value in required):
                raise ValueError("approved external assets require complete source, creator, licence, date, attribution and restrictions provenance")
            if not re.match(r"^https?://", self.source_url, flags=re.IGNORECASE):
                raise ValueError("approved external source_url must be HTTP(S)")
            if not re.match(r"^https?://", self.license_url, flags=re.IGNORECASE):
                raise ValueError("approved external license_url must be HTTP(S)")
            try:
                date.fromisoformat(self.downloaded_on)
            except ValueError as exc:
                raise ValueError("downloaded_on must be an ISO date (YYYY-MM-DD)") from exc

@dataclass(frozen=True)
class SfxListeningReview:
    status: str
    reviewer_note: str = ""
    event_matches: Optional[bool] = None
    naturalness_acceptable: Optional[bool] = None
    unwanted_artifacts: Optional[bool] = None

    def __post_init__(self) -> None:
        if self.status not in ("pending", "approved", "rejected"):
            raise ValueError("status must be pending, approved, or rejected")
        if not isinstance(self.reviewer_note, str):
            raise ValueError("reviewer_note must be text")
        checks = (self.event_matches, self.naturalness_acceptable, self.unwanted_artifacts)
        if any(value is not None and not isinstance(value, bool) for value in checks):
            raise ValueError("SFX review checks must be booleans or None")
        if self.status == "approved":
            if self.event_matches is not True or self.naturalness_acceptable is not True or self.unwanted_artifacts is not False:
                raise ValueError("approval requires event match, acceptable quality and no unwanted artefacts")
            if not self.reviewer_note.strip():
                raise ValueError("approval requires a human listening-review note")
