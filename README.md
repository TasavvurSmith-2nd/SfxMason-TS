# SfxMason-TS

## Purpose and ownership

SfxMason-TS is a curated sound-effects library and selection/assembly engine. It does **not** synthesize or procedurally generate sound effects in the approved Phase 1 direction.

- HyperAutomation-TS (HATS) owns story/scene decisions, approved sound events and the authoritative timeline.
- SfxMason-TS maintains the curated SFX catalogue, matches approved events to suitable assets, and prepares timed SFX placements/stems. Selection is deterministic but varies among equal-ranked matches; callers can pass recent asset IDs to avoid immediate repetition.
- SpeechMason-TS owns the shared final audio mix and master export.
- BgmMason-TS owns instrumental background music.
- SfxMason must not generate speech, dialogue or BGM, and must not invent story events.

## New library-first Phase 1 direction

Replace procedural SFX generation with a small, high-quality, reusable asset library. A curated collection of approximately 20–50 useful recordings is an adequate starting point; coverage and quality matter more than raw asset count. Reuse is achieved through selection, timing, layering, variation in placement and scene-aware combinations—not by regenerating the source sound.

### Approved acquisition sources

1. User-provided SFX files are the preferred/primary collection.
2. [Mixkit Sound Effects](https://mixkit.co/free-sound-effects/) is an approved candidate source.
3. [Freesound](https://freesound.org/) is an approved candidate source. Prefer individual CC0 assets where suitable; verify the exact licence of every downloaded file.

Pixabay is explicitly excluded. Do not add it as a source or dependency.

A source being free to download does not automatically make an asset copyright-free or suitable for commercial use. Verify the individual asset's licence and any conditions before admission. Do not assume all assets on a platform share one licence. Reject unclear, incompatible or non-commercial-only terms unless the user explicitly approves a documented exception. Do not describe royalty-free as copyright-free.

## Initial sound coverage

The initial library should prioritise useful, reusable categories such as:

- Footsteps: dry leaves, shallow water, wooden floor and snow.
- Knocking: wooden door and glass door.
- Water drops: drops into water/tub and drops onto metal.
- Nature/ambience: rain, breeze and thunder/flash-related effects where a suitable recording exists.
- Crowd: cheering.
- Water movement: pouring or emptying a bottle.
- Suspense: low impact / dramatic boom.

This is a starter coverage guide, not a requirement to collect hundreds of files. Add only useful, properly licensed assets.

## Library and asset catalogue

Each admitted asset should have a stable asset ID and a catalogue record containing, where available:

- Descriptive name, category, tags, material/surface, environment and intended use.
- Original filename, file format, sample rate, channel count and duration.
- Source platform, original asset URL, creator/uploader and download date.
- Exact licence name/version, licence URL and required attribution/notice.
- SHA-256 content hash and catalogue/schema version.
- Technical QC result and listening-review status.

Keep original source files intact. Any trimming, conversion, gain adjustment, fades or other processing must produce a clearly identified derived copy and retain a link to the original asset and its provenance. Never silently overwrite the source recording.

## Selection and assembly flow

Approved SoundEvent + authoritative timeline
→ event/request validation
→ catalogue search and asset suitability ranking
→ selected source asset(s)
→ timeline placement and optional approved processing/layering
→ technical QC and manifest
→ listening-review/approval gate
→ timed SFX handoff to SpeechMason-TS.

Selection must respect the Director-approved event, scene, start time, duration and intent. The engine must not invent events or substitute a materially different sound without an explicit suitability decision. It should avoid monotonous repetition when alternatives exist, while preserving deterministic/reproducible selection when required.

## Quality, provenance and storage

- Check file integrity, decodability, duration, sample rate, channels, clipping, silence, unwanted noise and perceptual relevance.
- Record exact source and licence provenance for every asset; preserve attribution and notices where required.
- A successful download or technical QC pass is not production approval.
- Use bounded temporary caching and safe cleanup. Do not place audio assets or model weights in StorageMason-TS.
- Do not bundle or redistribute raw third-party asset packs. Use assets only within the applicable licence terms.
- Keep the library portable and avoid unnecessary heavyweight models, hosted inference or GPU dependencies.

## Handoff

Return selected SFX assets/stems with event IDs, scene IDs, timeline placement, duration, processing details, provenance, hashes, QC status and a versioned manifest. SpeechMason-TS validates the handoff and performs final mixing/master export.

## Migration status

The procedural renderer, generation adapters, generation-only tests and preview utilities have been retired from `phase-1-foundation`. Director intake now yields approved SoundEvents directly, and provenance contracts accept user-provided or individually approved external library assets. The retained cache and WAV-QC foundations are now integrated into the library-first ingestion, processing and handoff pipeline.

The initial in-memory catalogue, deterministic event matching, timeline placement, versioned provenance manifest, bounded ZIP staging, PCM WAV and compressed-audio metadata inspection, and local CPU-only FFmpeg decoding are implemented. Event/cue handoff builders now create non-destructive, event-length PCM16 WAV derivatives at the shared 24 kHz mixer rate; trim/fade/gain/loop processing, source hashes, temporary-decoder cleanup and technical WAV QC are covered by unit tests. SFX handoff requires rights verification plus an approved human listening review. `approved_external` records require source URL, creator, licence name/version and URL, download date, attribution and restrictions; non-commercial-only terms are rejected unless the explicit exception flag is approved; `user_provided` is reserved for user-owned/recorded or directly permitted assets; third-party selections should use `approved_external` after individual licence verification. user-provided assets still require explicit permission evidence. Compressed sources and non-24 kHz WAVs are normalized locally; no cloud service or Python model dependency is used. Real user-asset/licence verification and human review remain pending, so this repository is not production-ready. Latest verified library-first CI run #53321087703 (run #265) passed 71 tests, including real local FFmpeg/FFprobe MP3/FLAC/OGG/M4A/AAC decode, ZIP sidecar preservation, human-review persistence, the full ZIP-to-handoff pipeline and compressed-FLAC-to-handoff integration.

## Progress and release gates

Do not claim the library architecture is implemented or production-ready until the catalogue, acquisition/ingestion, selection, timeline handoff, licence checks, QC, tests and real-asset verification are complete. Report progress only from verifiable work. Human listening approval remains distinct from technical test success.
