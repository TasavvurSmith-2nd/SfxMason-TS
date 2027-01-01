# SfxMason-TS

## Five governing rules
1. Study candidates as research inspiration; design and implement original methods.
2. Candidates are reference-only: never integrate, depend on, fork, vendor, copy or ship candidate code, models, weights, packages or adapters.
3. Keep development practical on Android/GitHub, lightweight and CPU-first where feasible, reproducible and GitHub Actions-friendly.
4. Pause and ask the user about material blockers, trade-offs, unclear requirements and licensing concerns.
5. Report verifiable per-repository and overall progress with milestone notes; percentages are not time estimates.

Candidate lists remain preserved as REFERENCE ONLY. The existing ARCHITECTURE.md is a prior draft and must be reconciled with this locked README before implementation relies on it.

## Purpose and ownership
SfxMason-TS independently generates sound effects, Foley and ambience for approved story events. HyperAutomation-TS owns story/scene decisions, event approval and the authoritative timeline. AudioMason-TS owns final mixing and master export. BgmMason-TS owns instrumental music. SfxMason does not generate BGM, speech or dialogue.

## Locked Phase 1 scope
- Accept only Director-approved sound events; never invent story events.
- Preserve event identity, scene/timeline references, timing, duration, intensity and provenance.
- Generate SFX through an original architecture informed by candidate research, not by integrating candidates.
- Support layered effects and controlled variation where useful.
- Return approved SFX stems/assets plus a versioned manifest to AudioMason-TS.
- Each repository owns its own asset acquisition mechanism. Do not store audio assets or model weights in StorageMason-TS; use temporary caching/cleanup and licensing/provenance checks.

## Generation architecture
Approved SoundEvent → validation and timeline resolution → acoustic intent interpretation → sound recipe/layer planning → original generation/rendering → timing and layer composition → technical/perceptual QC → stems and manifest handoff.

Core responsibilities: event contracts, acoustic intent, recipe/layer graph, original sound primitives or approved generation method, envelopes/material response, variation, ambience continuity, layer composition, QC and manifest export.

Procedural primitives may support deterministic tests, timing and controlled sound design. Simple tones/noise must not be presented as naturalistic production Foley. Real outputs require listening review before production approval.

## Candidate research pool — reference only
Preserve and study MOSS-SoundEffect v2.0 and all other candidates already listed in repository research notes. Candidate methods may inspire independently written ideas; no candidate repository, model, package, API adapter, code or weights may be integrated, forked, vendored or copied. Do not assume a candidate is suitable for CPU/Android or GitHub Actions.

## Output and handoff
- Export identified SFX assets/stems with event IDs and timing.
- Include scene/timeline IDs, format, duration, provenance, generation settings where applicable, QC status and versioned schema in the manifest.
- AudioMason validates the handoff and performs final mixing.
- Use bounded memory and temporary caching; clean temporary assets according to retention policy.
- Do not place audio assets or model weights in StorageMason-TS.

## Quality and release gates
Check event/timing correctness, continuity, variation, clipping, silence, corrupt files, sample-rate/channel assumptions and perceptual suitability. Preserve source/model versions and exact licenses/attribution for generated or acquired material. A successful render is not production approval.

## Verified repository status
This README records the approved direction. The current reset branch contains documentation only; do not claim generation modules, tests, CI passes or production-quality SFX exist unless present and verified.