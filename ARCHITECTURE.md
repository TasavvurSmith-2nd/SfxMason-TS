# SfxMason-TS — Locked Original Architecture

## Status and governing rules

This document is synchronized with the locked scope in README. Candidate repositories and tools listed there are **REFERENCE ONLY**. Their code, models, weights, packages, APIs, adapters, and assets must not be integrated, depended on, forked, vendored, copied, or shipped.

1. Study candidate methods only as inspiration for original design.
2. Do not integrate any candidate or candidate-derived implementation.
3. All audio rendering and inference must execute locally on CPU, including on GitHub Actions runners; no GPU requirement or hosted inference/API. Keep it lightweight, reproducible, Android-phone compatible and GitHub Actions-friendly.
4. Raise material blockers and decisions to the user; do not silently change locked requirements.
5. Report evidence-based progress per repository and overall. Percentages represent verified milestones, not time estimates.

The current phase-1-foundation implementation includes an original standard-library CPU procedural draft renderer, a PCM16 WAV technical-QC inspector, and a concrete ProceduralSfxEngineAdapter that validates SfxRequest values before producing SfxDraft output. GitHub Actions verifies generated WAVs and technical checks; this does not establish naturalistic production Foley or human listening approval.

## Purpose and ownership

SfxMason independently generates sound effects, Foley, and ambience for **Director-approved events**. It exports event-aligned stems and provenance/QC manifests for SpeechMason.

- HyperAutomation-TS / Director owns story and scene decisions, sound-event approval, and the authoritative timeline.
- SfxMason owns SFX/Foley/ambience design, generation/acquisition, event-specific QC, stems, and provenance.
- SpeechMason owns final mix, dialogue-aware ducking, and master export.
- BgmMason owns instrumental background music.
- Video/action analysis may provide evidence, but it cannot independently authorize a sound event.

SfxMason must never invent story events or add sounds merely because a visual model predicts them.

## Original event-to-sound pipeline

```text
Director-approved SoundEvent + authoritative timeline
        |
        v
Approval / Event Contract Validator
        |
        v
Acoustic Intent Compiler
  |-- event family / material / environment
  |-- attack / body / tail
  |-- intensity / distance / perspective
  |-- layering and variation intent
        |
        v
Generation / Acquisition Planner
  |-- original AI generation route where approved
  |-- original procedural route where appropriate
  |-- approved external-source acquisition where appropriate
        |
        v
Asset / Recipe Validation + Rights Gate
        |
        v
Layer Composer + Sample-Accurate Timeline Placement
        |
        v
Technical QC + Event-Relevance Review
        |
        v
Stem Export + Provenance Manifest
        |
        v
SpeechMason handoff
```

## Original module boundaries

| Module | Responsibility | Initial design |
|---|---|---|
| `event_contract` | Validate event ID, scene, approval, timebase, duration, and constraints. | Versioned JSON-compatible contracts. |
| `timeline_resolver` | Convert approved event timing to sample positions and tolerance windows. | Integer sample arithmetic. |
| `acoustic_intent` | Translate the approved description into explicit acoustic intent. | Project-owned rules; unknown mappings require review. |
| `layer_plan` | Describe component layers, roles, timing, and relative intensity. | Inspectable declarative graph. |
| `generation_router` | Choose an approved original generation/acquisition route based on event requirements. | Pluggable internal boundary; no candidate adapter. |
| `procedural_renderer` | Render effects suited to transparent procedural synthesis. | Independently written, seeded CPU primitives. |
| `asset_acquisition` | Generate or obtain approved sound assets for events that need richer source material. | Repo-owned acquisition mechanism with source/license validation. |
| `variation_engine` | Vary repeated footsteps, impacts, and movement while preserving event identity. | Deterministic per-event seeds and bounded parameter ranges. |
| `layer_composer` | Combine layers and preserve headroom. | Bounded-memory block processing. |
| `ambience_continuity` | Maintain approved ambience across scene intervals. | Explicit bed IDs and timeline overlap rules. |
| `sfx_qc` | Check format, clipping, silence, duration, timing, and event evidence. | Deterministic checks plus human listening state. |
| `manifest_export` | Export stems and event/source/recipe/QC metadata. | Versioned JSON and documented WAV format. |

## Event and output contracts

A Director-approved event includes:
- stable event and scene IDs;
- approval evidence and event category;
- description and optional material/environment hints;
- authoritative start time, optional duration, and allowed timing tolerance;
- intensity, distance, perspective, and layering intent where specified;
- references to the approved scene/timeline.

A rendered event result adds:
- exact source route (original generation, procedural rendering, or approved external acquisition);
- layer list and recipe/configuration version;
- deterministic seed where applicable;
- source/asset identifiers and rights/provenance evidence;
- output hash, measured duration, sample properties, and timeline placement;
- technical QC, event-relevance review, listening-review state, and warnings.

Event identity and scene/timeline references must survive all stages. Unsupported event families are returned for review instead of silently approximated.

## Generation quality and asset acquisition

Use the right generation route for the requested sound. Procedural oscillators, noise, envelopes, and resonators are useful for suitable designed effects, but **simple tones/noise must not be represented as naturalistic production Foley**. Footsteps, cloth movement, object handling, environmental textures, and complex impacts may require richer independently generated or approved source assets.

SfxMason owns its asset acquisition mechanism. It may generate assets through its supported, independently implemented AI route(s) and/or download required assets from approved external sources. Each acquired/generated asset must have a recorded source, creator/provider where applicable, license/permission, attribution requirements, intended-use limits, and integrity hash. Do not rely on unreviewed public downloads or candidate APIs.

Do not store audio assets or model weights in StorageMason-TS. Use temporary, size-bounded caches; clean temporary files after packaging and on failed runs. Keep only code, contracts, compact metadata, and test fixtures appropriate for the repository.

## Audio format and resource policy

- Use the shared handoff baseline of 24 kHz mono PCM16 WAV unless a verified event or downstream requirement justifies a documented alternative.
- Preserve sample-accurate event placement using integer arithmetic.
- Render and compose in bounded blocks; avoid unbounded full-scene arrays.
- Use deterministic seeds where a generation route supports reproducibility.
- Keep CI CPU-only and do not download model weights or large audio packs in ordinary tests.
- Distinguish deterministic technical QC from semantic relevance and perceptual quality.

## Build order

1. Lock the SoundEvent, approval, timebase, and output-manifest contracts.
2. Implement approval validation and sample-accurate timeline placement.
3. Implement acoustic-intent and layer-plan contracts.
4. Build original procedural primitives only for suitable effect families.
5. Design and validate the repo-owned AI-generation / approved-source acquisition path for richer effects.
6. Add controlled variation, ambience continuity, bounded-memory composition, and export.
7. Add technical QC, rights/provenance checks, and SpeechMason handoff.
8. Conduct human listening review for naturalness and event relevance.

## Acceptance gates

- Only Director-approved events can be rendered or acquired.
- Event identity, scene references, timing, duration, intensity, and provenance are retained.
- Repeated effects vary in a controlled, reproducible way where appropriate.
- Complex naturalistic Foley is not replaced by simple tones/noise and labelled production-ready.
- Every external asset has verifiable rights/provenance evidence.
- No audio assets or model weights are stored in StorageMason-TS.
- Temporary cache cleanup is tested.
- CPU CI verifies contracts, determinism, timing, format, and manifests.
- Production approval requires human listening review.


## Verified implementation status — 2027-01-02

- ProceduralSfxEngineAdapter (alias: ProceduralSfxAdapter) validates Director-approved SfxRequest contracts, supported event categories, duration/intensity/variation capabilities, WAV-only output and the fixed 24 kHz sample rate before rendering.
- The adapter returns a draft only. The human review approval helper remains the sole path to a final SfxArtifact and re-verifies the audio SHA-256 after QC.
- The original standard-library renderer consumes approved description, material, environment and perspective metadata; it produces deterministic Foley/ambience draft textures with bounded duration, seeded variation and PCM16 WAV output. Distant/background cues receive a softer, darker balance than close/foreground cues.
- Latest verified CPU workflow run #53296288640 (run #109) passed 53 tests, generated a 5-second WAV preview and manifest, uploaded the temporary review artifact, and cleaned the local audio cache.
- Naturalistic production Foley, richer approved-source acquisition and human perceptual approval remain unfinished. Technical QC and deterministic variation do not establish naturalness.
- Cache integrity, provenance, size limits, expiry and safe cleanup are covered by CI. Audio assets and model weights are not stored in StorageMason-TS or ResourceMason-TS.
