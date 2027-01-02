"""Versioned HATS Director intake for approved SFX event jobs.

This is an instruction/validation boundary only; it does not render sound.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .contracts import SoundEvent
from .engine import SfxRequest


ISSUER = "HyperAutomation-TS/Director"
SCHEMA_VERSION = "1.0"


def _required_text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} is required")
    return value


def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


@dataclass(frozen=True)
class DirectorSfxJob:
    request_id: str
    instruction_id: str
    timeline_duration_ms: int
    requests: tuple[SfxRequest, ...]


def parse_director_instruction(payload: dict[str, Any]) -> DirectorSfxJob:
    """Convert one HATS SFX instruction packet into validated event requests."""
    if not isinstance(payload, dict):
        raise ValueError("Director instruction must be a JSON object")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported Director instruction schema_version")
    if payload.get("issued_by") != ISSUER:
        raise ValueError("instruction must be issued by HyperAutomation-TS/Director")
    if payload.get("approved") is not True:
        raise ValueError("unapproved Director SFX jobs cannot be accepted")

    request_id = _required_text(payload, "request_id")
    instruction_id = _required_text(payload, "instruction_id")
    timeline_ms = _positive_int(payload.get("timeline_duration_ms"), "timeline_duration_ms")
    output = payload.get("output", {})
    if not isinstance(output, dict):
        raise ValueError("output must be an object")
    output_format = output.get("format", "wav")
    sample_rate = output.get("sample_rate_hz", 48000)
    events = payload.get("events")
    if not isinstance(events, list) or not events:
        raise ValueError("events must be a non-empty array")

    requests: list[SfxRequest] = []
    seen: set[str] = set()
    allowed = {"event_id", "scene_id", "description", "category", "start_ms",
               "approved", "duration_ms", "intensity", "material", "environment",
               "perspective", "tolerance_ms", "variation_seed"}
    for item in events:
        if not isinstance(item, dict):
            raise ValueError("each event must be an object")
        unknown = set(item) - allowed
        if unknown:
            raise ValueError("unsupported event fields: " + ", ".join(sorted(unknown)))
        event_id = _required_text(item, "event_id")
        if event_id in seen:
            raise ValueError(f"duplicate event_id: {event_id}")
        seen.add(event_id)
        event = SoundEvent(**item)
        if event.start_ms >= timeline_ms or (
            event.duration_ms is not None and event.start_ms + event.duration_ms > timeline_ms
        ):
            raise ValueError(f"event {event_id} falls outside the authoritative timeline")
        requests.append(SfxRequest(event, output_format, sample_rate))

    return DirectorSfxJob(request_id, instruction_id, timeline_ms, tuple(requests))
