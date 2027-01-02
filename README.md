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

- Branch: phase-1-foundation. The repository exposes ProceduralSfxEngineAdapter (also available as ProceduralSfxAdapter), a local CPU adapter that validates Director-approved SfxRequest values before generating an unapproved WAV draft.
- The adapter enforces the renderer's 24 kHz PCM16 WAV limit and validates category, duration, intensity and variation-seed capabilities. It does not bypass the separate human listening-review approval gate.
- The original renderer uses approved description, material, environment and perspective cues for deterministic Foley/ambience textures. Surface-aware footsteps, rain/wind ambience, and close-versus-distant balance are covered by tests.
- Latest verified CPU workflow run #53296288640 (run #109) passed 53 tests, generated a 5-second WAV draft and manifest, uploaded the review artifact, and cleaned its temporary audio cache.
- SfxArtifact creation still requires an explicit approved human review. Naturalistic production Foley and perceptual approval remain pending; technical QC is not a substitute for listening review.
- Repository-owned cache integrity, size limits, provenance checks, expiry and safe cleanup remain covered by CI. No audio assets or model weights are stored in StorageMason-TS or ResourceMason-TS.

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


Latest verified CPU workflow run #53295548791 (run #104) passed all 52 tests, generated and uploaded a five-second WAV draft plus manifest, and removed the temporary local audio asset after upload. Environment metadata now produces distinct rain and wind ambience drafts; perceptual approval remains pending.