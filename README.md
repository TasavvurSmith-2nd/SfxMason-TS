# SfxMason-TS

## Five governing rules
1. Study candidates as research inspiration; design and implement original methods.
2. Candidates are reference-only: never integrate, depend on, fork, vendor, copy or ship candidate code, models, weights, packages or adapters.
3. All audio rendering and inference must execute locally on CPU, including on GitHub Actions runners; no GPU requirement or hosted inference/API. Keep it lightweight, reproducible and Android-practical.
4. Pause and ask the user about material blockers, trade-offs, unclear requirements and licensing concerns.
5. Report verifiable per-repository and overall progress with milestone notes; percentages are not time estimates.

Candidate lists remain preserved as REFERENCE ONLY. ARCHITECTURE.md has been synchronized with this locked README.

## Purpose and ownership
SfxMason-TS independently generates sound effects, Foley and ambience for approved story events. HyperAutomation-TS owns story/scene decisions, event approval and the authoritative timeline. SpeechMason-TS owns final mixing and master export. BgmMason-TS owns instrumental music. SfxMason does not generate BGM, speech or dialogue.

## Locked Phase 1 scope
- Accept only Director-approved sound events; never invent story events.
- Preserve event identity, scene/timeline references, timing, duration, intensity and provenance.
- Generate SFX through an original architecture informed by candidate research, not by integrating candidates.
- Support layered effects and controlled variation where useful.
- Return approved SFX stems/assets plus a versioned manifest to SpeechMason-TS.
- Each repository owns its own asset acquisition mechanism. Do not store audio assets or model weights in StorageMason-TS; use temporary caching/cleanup and licensing/provenance checks.

## Generation architecture
Approved SoundEvent → SfxRequest validation → ProceduralSfxEngineAdapter → original CPU procedural renderer → PCM16 WAV draft + technical QC → listening-review gate → approved artifact and manifest handoff.

Core responsibilities: event contracts, acoustic intent, recipe/layer graph, original sound primitives or approved generation method, envelopes/material response, variation, ambience continuity, layer composition, QC and manifest export.

Procedural primitives may support deterministic tests, timing and controlled sound design. Simple tones/noise must not be presented as naturalistic production Foley. Real outputs require listening review before production approval.

## Candidate research pool — reference only
Preserve and study MOSS-SoundEffect v2.0 and all other candidates already listed in repository research notes. Candidate methods may inspire independently written ideas; no candidate repository, model, package, API adapter, code or weights may be integrated, forked, vendored or copied. Do not assume a candidate is suitable for CPU/Android or GitHub Actions.

## Output and handoff
- Export identified SFX assets/stems with event IDs and timing.
- Include scene/timeline IDs, format, duration, provenance, generation settings where applicable, QC status and versioned schema in the manifest.
- SpeechMason validates the handoff and performs final mixing.
- Use bounded memory and temporary caching; clean temporary assets according to retention policy.
- Do not place audio assets or model weights in StorageMason-TS.

## Quality and release gates
Check event/timing correctness, continuity, variation, clipping, silence, corrupt files, sample-rate/channel assumptions and perceptual suitability. Preserve source/model versions and exact licenses/attribution for generated or acquired material. A successful render is not production approval.

## Verified repository status
The phase-1-foundation branch contains Director-approved event/provenance contracts, an original standard-library CPU procedural renderer, PCM16 WAV technical QC, and a concrete `ProceduralSfxEngineAdapter` that validates `SfxRequest` values before producing a `SfxDraft`. The renderer supports deterministic foley and ambience drafts, including alternating heel-weight/ground-scrape footstep textures with surface-aware gravel, wood, grass/soil, snow and water variations, plus layered rain/water and wind textures; an earlier rain/wind preview was a 5-second mono PCM16 WAV at 24 kHz with technical QC passing (RMS −7.80 dBFS, no clipped samples; Actions run #54). The adapter does not bypass the human review gate: only an explicit approved listening review can create a final `SfxArtifact`; the artifact preserves event, scene, category and timeline start metadata; the approval gate re-hashes the actual WAV bytes after QC and rejects any post-render modification. A repository-owned `LocalAssetCache` now registers temporary generated/acquired assets with size limits, SHA-256/provenance checks, expiry metadata and cleanup; cache integrity, aggregate size caps, provenance-bound safe cleanup and expiry tests run in CI; the preview workflow registers the generated WAV in this cache and deletes the temporary audio/cache metadata after the review artifact is uploaded (47 tests passed in the latest run). This is still procedural draft audio, not naturalistic production Foley, and perceptual review remains pending. Each Actions run uploads a short WAV draft and versioned JSON manifest as a temporary one-day artifact; no audio assets or weights are stored in ResourceMason-TS or StorageMason-TS.

## Preserved candidate research list — reference only

| Candidate | Research direction |
|---|---|
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) | Procedural sound effects and Foley variation. |
| [FoleyCrafter](https://github.com/open-mmlab/FoleyCrafter) | Video-conditioned Foley generation and synchronization research. |
| [Tango](https://github.com/declare-lab/tango) | Text-to-audio generation research. |
| [AudioLDM 2](https://github.com/haoheliu/AudioLDM2) | Text/audio-conditioned generation and editing research. |
| [PANNs / AudioSet tagging](https://github.com/qiuqiangkong/audioset_tagging_cnn) | Audio event classification and tagging. |
| [Pydub](https://github.com/jiaaro/pydub) | Audio slicing, conversion, concatenation and processing patterns. |
| [Freesound API documentation](https://freesound.org/docs/api/) | External recording search/retrieval research; rights and attribution must be verified. |
| [SoundFile](https://github.com/bastibe/python-soundfile) | Audio file I/O and format handling. |
| MOSS-SoundEffect v2.0 | Text-conditioned sound-effect generation research. |

This list is preserved for research only. No listed project, code, package, API or model is an approved dependency. The shared Earshot reference must not be independently vendored or declared as a VideoMason dependency.


Latest verified CPU workflow run #53286552798 passed all 47 tests, generated and uploaded a five-second WAV draft plus manifest, and removed the temporary local audio asset after upload. Surface-specific footsteps remain draft textures pending listening review.