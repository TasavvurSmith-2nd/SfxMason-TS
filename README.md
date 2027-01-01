# SfxMason-TS

> **Phase 1 authority (2027-01-01):** Active scope is approved scene-timed sound effects, Foley/ambience planning, validated 24 kHz mono PCM16 WAV output, provenance manifests, and handoff to AudioMason-TS. The deterministic procedural renderer is a CI/timeline fallback, not naturalistic production Foley. MOSS-SoundEffect v2.0 is the retained Apache-2.0 GPU research candidate; it is not production-approved and has not passed real inference/listening validation. Stable Audio, Sonniss, and Sony Woosh are excluded from the active integration path for licensing/rights reasons. Historical candidate notes below are reference only unless explicitly re-approved.


SfxMason-TS is a modular AI sound effects production engine, designed by TasavvurSmith with ChatGPT as AI development partner.

## Purpose

SfxMason-TS is a provider-independent cinematic sound-design engine. It interprets Director-approved sound events and produces or sources Foley, environmental ambience, object interactions, and cinematic sound effects. It combines AI generation, procedural synthesis, and licensed sound-library retrieval behind replaceable adapters.

It is not a voice/TTS engine, a background-music composer, or the final audio mixer.

## System ownership and integration

- **HyperAutomation-TS** owns the Director, story/scene orchestration, immutable story/dialogue, shared timeline, sound-event schema, routing policy, and event approval.
- **SfxMason-TS** owns SFX interpretation, generation/sourcing, Foley, procedural synthesis, layering, spatial treatment, SFX-specific quality control, and SFX export.
- **VideoMason-TS** supplies validated action/physics event evidence and scene-time markers. It does not generate or approve sounds.
- **AudioMason-TS** receives approved SFX stems and timing/provenance metadata, then performs final audio mixing and master export.
- **BgmMason-TS** owns background music. SfxMason must not duplicate music composition or generation.

The Director is the only authority for story intent and whether a sound event is approved. SfxMason must not create a competing Director or silently invent sounds.

## Core requirements

| Capability | Requirement |
|---|---|
| Scene/event understanding | Interpret approved scene, shot, action, character, prop, location, and environment context. |
| Sound-event planning | Resolve event type, timing, duration, intensity, perspective, material, and priority. |
| Foley | Footsteps, clothing, body movement, handling, doors, tools, object movement, and surface contact. |
| Environmental sound | Rain, wind, thunder, fire, water, traffic, machinery, wildlife, and location ambience. |
| Cinematic SFX | Whooshes, impacts, crashes, transitions, rumbles, magical/fantastical effects, and designed accents. |
| Procedural synthesis | Generate repeatable sounds through oscillators, noise, filters, resonators, envelopes, and parameterized recipes. |
| AI sound generation | Generate sound from text and, where useful, video/action references. |
| Library retrieval | Search, preview, filter, and reuse licensed/approved recordings with provenance and attribution. |
| Layering and variation | Combine layers, create non-identical repetitions, manage loops, and avoid obvious repetition. |
| Spatial audio | Support panning, distance, perspective, occlusion, Doppler-like motion, and environment-aware reverberation where the renderer supports them. |
| Timeline synchronization | Align sounds to Director-approved event IDs and the shared scene time base. |
| Quality control | Check clipping, peaks, silence, unwanted noise, duration, timing, relevance, and asset integrity. |
| Asset management | Preserve stable IDs, hashes, model/source versions, licenses, attribution, and QC evidence. |
| Export | Deliver SFX stems and machine-readable event/timing manifests to AudioMason-TS. |

## Sound taxonomy

- **Foley and movement:** footsteps by surface/footwear, running, clothing rustle, body movement, hand/object handling, tools, doors, drawers, switches, and contact sounds.
- **Nature and environment:** rain, wind, thunder, flowing water, waves, fire, insects, birds, and location-specific ambience.
- **Mechanical and transport:** engines, vehicles, wheels, machinery, alarms, mechanisms, and object movement.
- **Impacts and destruction:** taps, knocks, hits, falls, breakage, crashes, debris, and material-specific collisions.
- **Cinematic design:** whooshes, risers, drops, stingers, drones, transitions, magical effects, and stylized accents.

Character dialogue and non-speech vocal performances (laughs, sighs, gasps, groans, cries, and similar voice events) belong to AudioMason-TS. Background music belongs to BgmMason-TS.

## Proposed component architecture

| Component | Responsibility |
|---|---|
| scene-event-interpreter | Convert Director-approved scene/action context into typed sound-event requests. |
| sound-design-director | Select sound category, intensity, perspective, material, duration, and required layers within the approved plan. |
| sfx-router | Route each request to AI generation, procedural synthesis, or licensed-library retrieval. |
| ai-sfx-adapters | Provider-neutral adapters for text-to-SFX and video/action-conditioned generation. |
| procedural-synth | Deterministic DSP synthesis, parameterized sound recipes, and seeded variation. |
| foley-engine | Footstep, movement, handling, surface-contact, and object-interaction sound design. |
| sound-library | Search, preview, license filtering, retrieval, and attribution capture for approved recordings. |
| layering-variation | Layer design, transient shaping, loop construction, and repetition variation. |
| spatial-audio | Panning, distance, perspective, occlusion, movement, and environment response. |
| timeline-sync | Convert approved event timestamps into sample-accurate or explicitly bounded audio placements. |
| sfx-qc | Validate technical quality, event alignment, source integrity, and review requirements. |
| asset-provenance | Store IDs, hashes, source/model versions, prompts/parameters, licenses, attribution, and QC. |
| sfx-export | Produce SFX stems, event manifests, and handoff metadata for AudioMason-TS. |

These are proposed logical boundaries, not claims that the modules have been implemented.

## Candidate repositories and research directions

Candidates are references for design patterns and evaluation. They are not approved dependencies. Before adoption, inspect the exact repository, license, model-weight terms, maintenance, runtime/hardware needs, and output quality.

| Candidate | Research use | Intended component |
|---|---|---|
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) | Procedural sound effects and Foley variation; shared candidate tracked by HyperAutomation-TS because VideoMason event workflows and SfxMason can both benefit. | Procedural synthesis / Foley |
| [FoleyCrafter](https://github.com/open-mmlab/FoleyCrafter) | Video-conditioned Foley generation and synchronization research. | AI SFX adapters / timeline sync |
| [Tango](https://github.com/declare-lab/tango) | Text-to-audio generation research. | AI SFX adapters |
| [AudioLDM 2](https://github.com/haoheliu/AudioLDM2) | Text/audio-conditioned generation and audio editing research. | AI SFX adapters / repair experiments |
| [PANNs / AudioSet tagging](https://github.com/qiuqiangkong/audioset_tagging_cnn) | Audio event classification and tagging. | Sound classification / QC assistance |
| [Pydub](https://github.com/jiaaro/pydub) | Audio slicing, conversion, concatenation, and processing patterns. | Audio processing utilities |
| [Freesound API](https://freesound.org/docs/api/) | Search and retrieve recordings with source and license metadata. | Sound library |
| [SoundFile](https://github.com/bastibe/python-soundfile) | Reading/writing audio files and format handling. | Audio I/O |

The shared Earshot candidate must not be independently vendored or declared as a VideoMason dependency. HyperAutomation-TS owns its cross-engine research record and shared sound-event contract. SfxMason may evaluate it through a documented adapter boundary after the audit.

## Shared sound-event contract

A sound request should be traceable to an approved Director event. The planned event record includes:

- event_id, scene_id, and optional shot_id, action_id, character_id, or prop_id;
- event_type, semantic description, and approved source/trigger evidence;
- start, optional duration, timing tolerance, and shared timeline reference;
- optional surface/material, intensity, perspective, distance, spatial position, and variation hints;
- selected route (AI-generated, procedural, or library);
- asset ID, source/model version, prompt or synthesis parameters, and deterministic seed where available;
- license identifier, source URL, creator/attribution text, and any usage restrictions;
- QC status, warnings, and review/approval state.

VideoMason may provide action/physics evidence such as foot contact, landing, prop collision, door movement, or water interaction. Such evidence does not itself authorize sound. HyperAutomation's Director approves the event and SfxMason processes only approved requests.

## Generation and routing policy

1. Prefer a suitable, already approved and licensed asset when it meets the creative and technical requirements.
2. Use procedural synthesis for deterministic, repeatable events and parameterized variations.
3. Use AI generation for complex, distinctive, or difficult-to-source sounds, including video-conditioned Foley where quality justifies it.
4. Keep each route replaceable; no single model or library should become the architecture.
5. Do not claim exact physical synchronization when the model only provides approximate timing. Record alignment confidence and route uncertain events for review.
6. Preserve source prompts, parameters, versions, seeds, and asset hashes to support reproducibility.

## Quality and acceptance criteria

A production-ready SFX path must demonstrate:

- Event coverage: every generated/sourced sound maps to an approved Director event.
- Timing: event placement is aligned to the shared scene timeline within a declared tolerance.
- Relevance: the sound matches the approved action, object, material, and environment.
- Continuity: recurring ambience and repeated objects remain perceptually consistent across adjacent shots.
- Variation: repeated footsteps/impacts do not sound unnaturally identical unless intentional.
- Technical integrity: no unintended clipping, corrupt files, excessive silence, or unsupported sample-rate/channel assumptions.
- Spatial plausibility: distance, direction, movement, and occlusion are respected where requested and supported.
- Provenance: every sourced asset has verified usage rights and attribution metadata; generated assets retain model/source metadata.
- Mode enforcement: Visual Only mode produces zero SFX. Story Audio mode produces only approved SFX events.
- Handoff: AudioMason receives stems, event IDs, timing, provenance, and QC status in a documented package.

## Planned development phases

1. **Foundation:** event schema, Director approval contract, asset/provenance model, and audio handoff contract.
2. **Library retrieval:** searchable source catalogue, license filters, preview, attribution, and asset reuse.
3. **Procedural synthesis:** deterministic Foley recipes, impacts, footsteps, movement, and environmental layers.
4. **AI generation:** text-to-SFX and video/action-conditioned generation adapters.
5. **Sound design:** layering, variation, loops, spatial treatment, and ambience continuity.
6. **Synchronization:** scene-event timing, timeline validation, and VideoMason event-evidence integration.
7. **QC:** automated technical checks, semantic review signals, and human approval escalation.
8. **Integration:** AudioMason mixer handoff, ResourceMason-TS storage, and end-to-end render proof.

## Storage and licensing rules

- Store approved outputs and required metadata through the existing StorageMason-TS / ResourceMason-TS contracts; do not introduce a separate storage backend.
- Check quota before generating or downloading assets.
- Preserve permanent asset IDs, hashes, source/model versions, and audit records.
- Never assume a public download is commercially reusable. Verify each recording's exact license and attribution obligations.
- Do not store or ship an asset when its rights are unclear or incompatible with the intended project.

## Current status

**Architecture and research plan only.** No candidate model, repository, library, or processing package is approved or claimed integrated. No production SFX generation, synchronization, or QC workflow is claimed implemented.


## Phase 1 locked scope (2027-01-01)

This section supersedes the broader research roadmap below for the first production phase.

- Process only Director-approved SFX events; preserve event IDs and shared-timeline timing.
- Initial output: correctly timed, usable sound effects for image-based storytelling, including Foley, environmental sounds, impacts and transition accents when requested.
- Return SFX assets/stems plus timing, provenance and QC metadata to AudioMason-TS.
- No dialogue, vocal performances or BGM generation in this repository.
- Advanced spatial audio, broad model/library integrations and elaborate procedural synthesis are deferred until the basic approved-event-to-audio path is proven.
- Provider/model selection remains open; no candidate is treated as integrated merely because it appears in the research notes.

The initial code establishes validated event/package contracts only. It does not yet generate audio.


## Executable prototype status

The Phase 1 branch now includes a deterministic 16-bit PCM WAV prototype renderer for approved SFX events and a scene-timeline package renderer. It is useful for validating event timing, packaging and pipeline wiring. Its synthesized tones/noise are **not yet production-quality Foley**. A recorded-library or validated generative adapter is still required for naturalistic axe, water, footsteps and environmental sounds.


## SFX backend evaluation shortlist (not yet integrated)

**Sony AI Woosh** is the first research candidate for text-to-audio sound effects. Its public repository describes T2A generation (Woosh-Flow / Woosh-DFlow), video-to-audio generation, open weights, and CPU/CUDA installation paths. Before integration, audit each checkpoint's specific license, memory/runtime on the intended execution target, and whether generated clips meet timing and naturalness requirements. https://github.com/SonyResearch/Woosh

The current procedural WAV renderer remains a deterministic test fallback only; it is not a substitute for realistic Foley. Candidate integration is gated on repeatable tests for water splash, axe impact, footsteps, wind/forest ambience, cloth movement and cinematic accents.


## Phase 1 implementation clarification

The earlier status paragraph above predates the current branch implementation. The Phase 1 branch now contains provider-neutral event/package contracts and a deterministic PCM WAV prototype renderer for approved events. This renderer validates pipeline timing and packaging only; it is not naturalistic Foley and no production AI/library backend is integrated. The renderer must not be described as production SFX generation.


## Machine-readable Phase 1 handoff

SFX now writes a versioned JSON handoff manifest containing approved event IDs, scene timing, category, intensity, action provenance, and WAV format/sample-rate metadata. Unapproved events are excluded from the manifest.


## Licensing correction — Sony AI Woosh (2027-01-01)

**Woosh is not approved for this monetized/commercial production path.** Sony's official repository states that its public model weights are released under CC-BY-NC; the v1.0.0 release repeats that restriction. The inference code's MIT/Apache licensing does not override the non-commercial checkpoint license. Keep Woosh as research-only and do not download, integrate, or ship its public checkpoints for commercial outputs unless a separate commercial license is obtained. Sources: https://github.com/SonyResearch/Woosh and https://github.com/SonyResearch/Woosh/releases/tag/v1.0.0

The next SFX evaluation should prioritize commercially usable licensed sound libraries or a model whose exact checkpoint license explicitly permits the intended commercial use. The procedural renderer remains a test fallback only.


## Commercially viable SFX candidate update (2027-01-01)

A stronger candidate has been identified for the next controlled SFX benchmark:

### Stable Audio 3.0 Small SFX — evaluation candidate, not yet integrated

- Stability AI's official model comparison identifies **Stable Audio 3.0 Small SFX** as a 433M-parameter model for sound-effect generation, with outputs up to 120 seconds and CPU/consumer-hardware deployment.
- Stability AI describes the Stable Audio 3.0 family as trained on licensed and Creative Commons material. The open-weight Small SFX model is governed by the Stability AI Community License, not an unrestricted OSI open-source license.
- The Community License is available without a license fee to qualifying creators and organizations below USD $1M annual revenue. Above that threshold, an Enterprise license is required. Review the full current agreement and any registration requirements before production use.
- Benchmark it on the Phase 1 event set: water splash, axe impact, footsteps, wind/forest ambience, cloth movement and cinematic accents. Validate semantic relevance, clean timing, repeatability, artifact rate and CPU runtime before selecting it.
- No adapter or production inference is claimed yet.

Official references:
- Model comparison and CPU deployment: https://stability.ai/guides/stable-audio-3-model-comparison-guide
- Model family and licensed-data statement: https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models
- License and revenue threshold: https://stability.ai/license
- Self-hosted licensing and CPU notes: https://stability.ai/explainers/self-hosted-vs-api-generative-audio-choosing-a-deployment-model

### Sonniss GDC 2026 — licensed-library candidate

The official GDC 2026 bundle advertises 7.47 GB+ and 347+ files, royalty-free commercial use and no attribution requirement for synchronized media projects. The bundle license permits use in finished films/videos but prohibits supplying the sound files themselves as a library, sample pack or standalone asset. It also prohibits AI/ML training. Treat the files as a personally licensed source collection, not redistributable repository assets: do not commit the raw bundle to GitHub or copy it into shared/network storage without confirming that the exact license permits that storage arrangement. Each downloaded bundle must retain its own license record.

Official references:
- Bundle and track-list information: https://gdc.sonniss.com/
- Current GDC bundle license (version 2.0, effective 27 August 2026): https://sonniss.com/gdc-bundle-license/

**Current decision:** Stable Audio 3.0 Small SFX is the first model candidate to benchmark; Sonniss GDC 2026 is a possible personally licensed fallback library. Neither is integrated or approved until the exact license and output tests pass.



## Candidate filter and new SFX model (2027-01-01)

The previous Stable Audio / Sonniss / Woosh notes are superseded for this implementation pass:

- **Stable Audio 3.0 Small SFX:** skipped. It uses the Stability AI Community License rather than a simple permissive model license.
- **Sonniss GDC library:** skipped for this automated integration path because the bundle license has distribution/storage and AI-training restrictions that complicate repository and pipeline handling.
- **Sony AI Woosh public weights:** skipped for commercial production because the public checkpoints are CC-BY-NC.
- These exclusions are deliberate. Do not add them to runtime dependencies or download their assets for this project.

### MOSS-SoundEffect v2.0 — new SFX candidate

- Model: `OpenMOSS-Team/MOSS-SoundEffect-v2.0`.
- License: Apache-2.0 for the model/repository, with its isolated Python package also declaring Apache-2.0.
- Model: 1.3B-parameter text-to-audio DiT; generates environmental, urban, animal/creature and human-action sound effects, up to 30 seconds at 48 kHz.
- Prompt languages documented: English and Chinese. For our Hindi story pipeline, candidate prompts should be authored/translated into concise English action descriptions; this is a prompt-language limitation, not a Hindi voice limitation.
- Runtime: upstream recommends Python 3.12 and a CUDA 12.8 environment. The documented inference example uses a CUDA device and BF16. The checkpoint is about 11.2 GB, so it is **not** a fit for the current CPU-only CI or Android device. Treat it as a remote-GPU evaluation candidate only.
- First listening set: axe impact, water splash, footsteps, wind/forest ambience, cloth movement, fairy/magical accent and cinematic transition hit. Validate prompt adherence, transient timing, noise/artifacts, repeatability and ability to trim/align to exact event windows.
- No model adapter is marked production-ready until an actual generation run and WAV inspection pass.

Official references:
- Model card and output capabilities: https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0
- Official model package and install/API: https://github.com/OpenMOSS/MOSS-TTS/tree/main/moss_soundeffect_v2
- Official Apache-2.0 model-family statement: https://github.com/OpenMOSS/MOSS-TTS

**Updated decision:** MOSS-SoundEffect v2.0 is the only new generative SFX candidate retained in the permissive-license shortlist. The deterministic procedural renderer remains the CI/timing fallback until GPU-generated clips pass real listening tests. Do not claim production-quality SFX yet.




## MOSS candidate adapter implementation

The optional `MossSoundEffectAdapter` is now present in `src/sfxmason/candidates.py`, with a standalone runner at `scripts/moss_sfx_candidate.py`. It uses the upstream `MossSoundEffectPipeline.from_pretrained` API, enforces the model's 30-second maximum, and normalizes generated output to 24 kHz mono 16-bit PCM WAV for downstream AudioMason compatibility.

Core CI tests only validate the request contract and duration limits. They do not import the large model runtime, download weights or claim generation success. Actual inference requires the upstream Python 3.12 / CUDA 12.8 environment and a compatible GPU. Do not wire this candidate into the default scene renderer until generated samples pass listening and timing checks.

Example (on the isolated compatible GPU environment):

```bash
PYTHONPATH=src python scripts/moss_sfx_candidate.py \
  --prompt "A heavy axe strikes a tree trunk, followed by a short wooden crack" \
  --seconds 2.5 \
  --output ./samples/axe-impact.wav
```



---

## Phase 1 authoritative implementation status — 2027-01-01

This section supersedes any broader future-roadmap wording above for the current implementation phase.

### Locked Phase 1 scope

SfxMason-TS generates approved non-speech sound effects only. It does not generate dialogue, narration, TTS voices, or background music. It must preserve Director-approved event IDs, scene timing, approval state, and provenance in its output handoff.

### Current implementation

- Deterministic procedural PCM WAV renderer for environment, impact, cinematic, and Foley-style timing tests.
- Scene-timeline package rendering and versioned JSON handoff manifest containing approved events, scene/timeline identifiers, audio format, and provenance.
- Optional Apache-2.0 MOSS-SoundEffect v2.0 adapter and candidate CLI. The model supports text-to-SFX generation up to 30 seconds at 48 kHz; the adapter normalizes outputs to 24 kHz mono PCM16 for AudioMason compatibility.
- Unit tests validate event approval, timing/manifest contracts, candidate request limits, and handoff behavior.

### Candidate and quality status

MOSS-SoundEffect v2.0 is the retained generative SFX candidate for controlled GPU evaluation, not a production-approved backend. Its upstream model is a 1.3B-parameter research release and requires an isolated compatible CUDA environment; core CI does not download weights or run inference. The procedural renderer is a deterministic pipeline/timing fallback, not naturalistic Foley or finished production SFX.

No generated SFX is production-approved until real outputs pass listening review for prompt match, naturalness, artifacts, timing, dynamic range, scene fit, and provenance/license checks. Passing unit tests verifies software contracts only.
