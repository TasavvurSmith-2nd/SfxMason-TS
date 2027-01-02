# SfxMason-TS — Library-First Architecture

## Architecture status

The approved Phase 1 direction is a curated, reusable sound-effects library plus event-aware selection and timeline assembly. Procedural SFX generation is superseded and is not part of the target architecture. This document supersedes older generation-oriented descriptions in this file.

The procedural renderer, generation adapters, generation-only tests and preview utilities have been retired from phase-1-foundation. The approved-event contract, provenance model, catalogue/matcher, timeline placement, local audio decoding, non-destructive PCM16 processing, review-gated handoff artifacts and technical WAV QC are implemented with deterministic unit tests. Real user-asset/licence verification and human listening approval remain pending.

## Governing boundaries

- HATS / Director owns story and scene decisions, approved SoundEvents and the authoritative timeline.
- SfxMason owns SFX asset ingestion, catalogue, licence/provenance records, event-to-asset matching, timing and SFX handoff.
- SpeechMason owns final audio mixing, dialogue-aware ducking and master export.
- BgmMason owns instrumental music.
- SfxMason must not invent events or add effects merely because a visual model predicts them.
- No procedural sound generation, AI sound generation or hosted sound-generation service in the approved Phase 1 target.
- Keep runtime lightweight, deterministic where appropriate, CPU/local, Android-practical and GitHub Actions-friendly.
- Do not store audio assets or model weights in StorageMason-TS.

## Approved asset sources

1. User-provided SFX files: preferred primary collection.
2. Mixkit: approved candidate source, subject to the applicable asset licence.
3. Freesound: approved candidate source; prefer individually verified CC0 assets where suitable.

Pixabay is explicitly excluded. Do not add Pixabay URLs, dependencies or acquisition paths.

A platform is not a blanket licence. Verify each individual asset's exact licence and permitted use. Preserve creator, original URL, licence name/version and URL, download date, attribution/notice requirements and any use restrictions. Reject unclear, incompatible or non-commercial-only terms unless the user explicitly approves a documented exception. Do not call royalty-free copyright-free.

## Target pipeline

```text
Director-approved SoundEvent + authoritative timeline
        |
        v
Event / approval contract validation
        |
        v
Curated catalogue query and suitability ranking
        |
        v
Selected licensed source asset(s)
        |
        v
Timeline placement + optional non-destructive processing
        |
        v
Technical QC + event relevance + listening review
        |
        v
Versioned provenance manifest + SFX stem handoff
        |
        v
SpeechMason final mix
```

## Target module responsibilities

| Module | Responsibility |
|---|---|
| Event contract | Validate approved event ID, scene, category, start, duration, constraints and approval evidence. |
| Asset ingestion | Inspect supplied/downloaded files, validate decodability and register only eligible assets. |
| Licence gate | Require per-asset licence/provenance evidence before catalogue admission. |
| Catalogue/index | Store stable asset IDs, tags, surface/material/environment, format metadata, hash and review state. |
| Asset selector | Match approved event intent to existing assets; return no-match/review-needed rather than inventing a sound. |
| Timeline resolver | Place selected asset(s) against the authoritative timeline using sample-accurate integer arithmetic. |
| Variation/combination | Reuse assets through approved offsets, trims, gain, fades, layering and alternative takes; preserve source identity and avoid repetitive sequencing where alternatives exist. |
| Audio processor | Create derived copies only; preserve original source assets unchanged and traceable. |
| SFX QC | Check integrity, duration, sample rate, channels, clipping, silence, noise/artifacts and event suitability. |
| Manifest/handoff | Export event/scene/timing, selected asset IDs, processing, hashes, provenance, licence and QC/review status. |

## Initial catalogue coverage

A curated starting library of approximately 20–50 strong recordings is sufficient; no target of hundreds of files.

- Footsteps: dry leaves, water, wooden floor, snow.
- Knocking: wooden door, glass door.
- Water drops: into water/tub, onto metal.
- Nature: rain, breeze, thunder/flash-related sound where a suitable asset exists.
- Crowd: cheering.
- Water movement: bottle pouring/emptying.
- Suspense: deep impact / boom.

Coverage is a guide, not an instruction to source low-quality or unlicensed files.

## Asset record

Every admitted asset should have a stable ID and, where available:

- Descriptive name, category, tags, material/surface, environment and intended use.
- Original filename, format, sample rate, channel count and duration.
- Source platform, original asset URL, creator/uploader and acquisition date.
- Exact licence name/version and URL, attribution/notice requirements and use restrictions.
- SHA-256 hash, catalogue/schema version and technical QC result.
- Listening-review status and suitability notes.

Original files remain immutable. Trimming, conversion, fades, gain changes or other edits create a separately identified derived asset linked to the original by ID and hash.

## Processing and resource policy

- The shared audio handoff baseline is 24 kHz mono or stereo PCM16 WAV. Local FFmpeg normalization converts compressed or non-24 kHz source audio to this mixer-compatible rate; preserve channel count where supported.
- Preserve source audio and provenance; do not destructively edit originals.
- Use bounded temporary caching, verify hashes before use and clean temporary copies safely.
- Do not place audio assets or model weights in StorageMason-TS.
- Do not bundle or redistribute raw third-party packs as standalone stock libraries.
- Ordinary CI must not bulk-download external audio. Use small synthetic test fixtures or user-approved test assets with clear rights.
- External acquisition is an explicit ingestion operation, not a hidden network dependency during normal rendering.

## Current implementation note

The local ingestion foundation safely stages WAV/MP3/FLAC/OGG/M4A/AAC members from ZIP archives and preserves licence/provenance sidecars (.txt/.md/.json/.pdf/.html/.htm/.csv/.xml plus extensionless LICENSE/LICENSES/NOTICE/ATTRIBUTION/README/CREDITS/COPYRIGHT) under a separate metadata folder. It rejects path traversal, links, encrypted entries and oversized archives, and reports unsupported files. FFprobe inspects WAV and supported compressed formats; registration records source duration, sample rate, channels, size and SHA-256 without modifying originals. At handoff, local FFmpeg decodes compressed or non-24 kHz sources to 24 kHz PCM16 WAV, then non-destructive event-length processing and technical WAV QC run before an artifact is emitted. Registration and handoff both preserve source hashes. Detailed SFX listening decisions are persisted in the catalogue; pending assets remain flagged, rejected assets are excluded from matching, and only an approved review can pass handoff. Technical inspection does not replace event relevance or human approval.

## Migration and acceptance gates

1. Preserve and inspect event/timeline contracts, artifact identity, QC, manifest, cache integrity and approval foundations.
2. Replace generation-oriented request/adapter boundaries with library ingestion and catalogue/selection contracts.
3. Add per-asset licence/provenance validation and immutable source registration.
4. Add deterministic asset selection and sample-accurate timeline placement.
5. Adapt processing, QC, manifest and SpeechMason handoff to selected source assets.
6. Replace generation-specific tests and preview workflow steps with library-focused tests and safe fixtures.
7. Verify real supplied/downloaded assets, rights records, event matching and listening approval before production readiness.

Production readiness requires all of the following: approved event only; suitable existing asset; verified licence/provenance; preserved event/scene/timeline identity; correct timing; valid output and hash; QC pass; human listening approval; and a compatible SpeechMason handoff.
