# SfxMason-TS

## Five governing rules

1. **Original architecture from candidate research:** Study the methods, workflows and tools of every listed reference candidate, then design and implement our own independently written architecture and methods inspired by useful general ideas.
2. **No candidate integration:** Candidates are research references only. Do not integrate, depend on, fork, vendor, copy or ship candidate code, models, weights, packages or runtime adapters. No candidate is an implementation dependency.
3. **Phone and GitHub compatibility:** Keep code and architecture practical for the user's Android-phone workflow and GitHub-based development: lightweight, CPU-first where feasible, minimal setup, reproducible tests and GitHub Actions compatibility. Do not assume desktop GPU access.
4. **Consult on complications:** If a blocker, material trade-off, unclear requirement, licensing/copyright concern or architecture decision arises, pause the affected decision and ask the user. Do not silently expand scope or make a risky assumption.
5. **Verifiable progress reporting:** Report per-repository and overall progress percentages with milestone notes. Percentages must represent completed, verifiable work, identify blockers and pending decisions, and must not be presented as time estimates. Give realistic remaining-time ranges only when evidence supports them.

These rules govern planning, code, tests, dependencies, documentation and future integrations. Candidate lists are preserved as **REFERENCE ONLY**; their presence does not authorize integration.

**Architecture document:** [ARCHITECTURE.md](./ARCHITECTURE.md) is the current original, CPU-first design. It supersedes any older wording below that might imply candidate adapters, model routers, candidate benchmarking for adoption, or direct provider integration. Candidate tables remain preserved as research references only.


**Phase 1 status — 2027-01-01**

SfxMason-TS owns approved, scene-timed sound effects, Foley and ambience generation, provenance, and a versioned handoff to AudioMason-TS. It is not a TTS engine, BGM composer, or final audio mixer.

## Locked Phase 1 scope
- Accept only Director-approved sound events.
- Represent event category, scene, description, timing, duration, intensity and action provenance.
- Render a scene-level SFX stem in 24 kHz mono PCM16 WAV.
- Export a versioned JSON manifest with audio format, event timing and provenance.
- Hand the stem and manifest to AudioMason-TS for final mixing.

## Current repository state after reset

The implementation files have been cleared. Earlier Phase 1 implementation notes are superseded by this reset. No candidate adapter, model integration or production workflow is currently present. Work restarts from the approved scope and the five governing rules above.

## Generation paths

### Procedural renderer
The procedural renderer is deterministic and useful for CI, timing, integration and handoff tests. Its synthesized tones/noise are not naturalistic Foley and are **not production-quality SFX**.

### MOSS-SoundEffect v2.0 reference candidate — not an integration
- Apache-2.0 research candidate from OpenMOSS-Team.
- Text-conditioned environmental, human-action, animal/creature and other sound-effect generation.
- Requires a compatible CUDA GPU and substantial model memory; it is not an Android/CPU inference path.
- A hypothetical adapter would normalize output to 24 kHz mono PCM16 WAV for AudioMason.
- No real inference/listening acceptance has yet been completed. It is not production-approved.

Other candidates were excluded from the active path where licensing, commercial-use terms or scope did not meet the project gate. Do not add a sound library or model without reviewing its exact code, weights, asset and dependency terms.

## Basic API
~~~python
from sfxmason import SoundCategory, SoundEvent, SoundPackage
from sfxmason import render_package, write_manifest

event = SoundEvent(
    event_id="door-impact-01",
    scene_id="scene-01",
    category=SoundCategory.IMPACT,
    description="A heavy door closes",
    start_ms=1200,
    duration_ms=900,
    intensity=0.7,
    approved=True,
)
package = SoundPackage(scene_id="scene-01", events=(event,))
render_package(package, "scene-01-sfx.wav")
write_manifest(package, "scene-01-sfx.wav", "scene-01-sfx.json")
~~~

## Validation
Run the repository test suite with:

~~~bash
python -m pytest
~~~

Core CI does not download model weights or run GPU inference. Candidate generation must be tested on compatible hardware and reviewed by listening before any production use.

## Handoff contract
The manifest identifies engine SfxMason-TS, schema version 1.0, scene ID, timeline ID, relative or absolute audio path, and 24 kHz mono PCM16 WAV format. It records approved event IDs, categories and timing. AudioMason-TS validates the referenced WAV and checks scene/timeline compatibility when combining SFX and BGM.

## Explicit limitations
- No production-quality naturalistic Foley or SFX library is approved yet.
- Procedural output is an integration fallback only.
- MOSS-SoundEffect remains reference-only; no GPU inference or integration is part of this project.
- Spatial audio, advanced layering, asset-library retrieval and automated perceptual QC are not claimed as completed Phase 1 features.

## Release and licensing gate
Preserve upstream license and NOTICE material for model code, weights, dependencies and any imported audio assets. Verify commercial rights and attribution before distribution. Never mark a generated or sourced asset production-approved merely because it rendered successfully.

**Current branch:** phase-1-foundation. No production SFX quality sign-off has been made.
