# SfxMason-TS

**Phase 1 status — 2027-01-01**

SfxMason-TS owns approved, scene-timed sound effects, Foley and ambience generation, provenance, and a versioned handoff to AudioMason-TS. It is not a TTS engine, BGM composer, or final audio mixer.

## Locked Phase 1 scope
- Accept only Director-approved sound events.
- Represent event category, scene, description, timing, duration, intensity and action provenance.
- Render a scene-level SFX stem in 24 kHz mono PCM16 WAV.
- Export a versioned JSON manifest with audio format, event timing and provenance.
- Hand the stem and manifest to AudioMason-TS for final mixing.

## Implemented
- Typed contracts for Foley, environment, impact and cinematic events.
- Strict validation for IDs, scene membership, timing, intensity, approval state and unique event IDs.
- Deterministic procedural WAV renderer and scene-timeline package renderer.
- Empty or unapproved-only packages are rejected.
- Versioned JSON manifest writer; only approved events are included.
- Optional MOSS-SoundEffect v2.0 adapter for text-to-SFX generation, output validation and normalization to the shared 24 kHz mono PCM16 format.
- Unit tests for contracts, manifests, renderer behavior and candidate adapter command/validation behavior.

## Generation paths

### Procedural renderer
The procedural renderer is deterministic and useful for CI, timing, integration and handoff tests. Its synthesized tones/noise are not naturalistic Foley and are **not production-quality SFX**.

### MOSS-SoundEffect v2.0 candidate
- Apache-2.0 research candidate from OpenMOSS-Team.
- Text-conditioned environmental, human-action, animal/creature and other sound-effect generation.
- Requires a compatible CUDA GPU and substantial model memory; it is not an Android/CPU inference path.
- The adapter normalizes output to 24 kHz mono PCM16 WAV for AudioMason.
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
- MOSS-SoundEffect is a GPU research candidate pending real inference and listening checks.
- Spatial audio, advanced layering, asset-library retrieval and automated perceptual QC are not claimed as completed Phase 1 features.

## Release and licensing gate
Preserve upstream license and NOTICE material for model code, weights, dependencies and any imported audio assets. Verify commercial rights and attribution before distribution. Never mark a generated or sourced asset production-approved merely because it rendered successfully.

**Current branch:** phase-1-foundation. No production SFX quality sign-off has been made.
