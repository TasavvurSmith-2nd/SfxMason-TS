# SfxMason-TS — Original Architecture v0.1

## Status and design constraints

This is an original, CPU-first design. Every project in the README candidate table is research reference only. No candidate code, model, weights, API, package, adapter or asset may be integrated, copied, forked or vendored.

Initial development prioritizes deterministic procedural synthesis and reproducible event timing. It does not claim that simple generated tones are realistic Foley. External sound-library acquisition is held behind a separate rights/provenance gate; no unreviewed source API or recording is assumed.

## Responsibility boundary

HyperAutomation-TS approves the event and owns story intent and timeline authority. VideoMason may supply action evidence but cannot authorize a sound. SfxMason turns approved events into designed sound layers, performs SFX-specific QC and exports stems plus event/provenance manifests. AudioMason owns final mixing. BgmMason owns music.

## Original event-to-sound pipeline

```text
Director-approved SoundEvent
        |
        v
Event Validator + Timeline Resolver
        |
        v
Acoustic Intent Compiler
  |-- event family / material / environment
  |-- attack / body / tail
  |-- intensity / distance / perspective
  |-- repeat variation seed
        |
        v
Recipe Planner
  |-- layer graph
  |-- oscillator / noise / resonator sources
  |-- filters / envelopes / modulation
  v
CPU Procedural Renderer
        |
        v
Layer Composer + Timeline Placement
        |
        v
Technical QC + Event Evidence
        |
        v
Stem Export + Provenance Manifest
        |
        v
AudioMason handoff
```

## Original modules

| Module | Responsibility | Initial implementation shape |
|---|---|---|
| `event_contract` | Validate approved event ID, scene, timebase, duration and constraints. | Versioned JSON-compatible Python dataclasses. |
| `timeline_resolver` | Convert event time to sample positions and bounded timing windows. | Integer sample arithmetic; no floating-point drift in placement. |
| `acoustic_intent` | Convert event description into a transparent set of acoustic parameters. | Small rule tables and explicit recipe IDs; unknown mappings require review. |
| `recipe_graph` | Describe layers, source types, envelopes, filters and modulation. | Project-owned declarative recipe format. |
| `source_primitives` | Generate oscillator, deterministic noise and resonant components. | Python standard library first; seeded randomness. |
| `envelope_shaper` | Shape attack, sustain, decay and release. | Sample-count-based envelopes. |
| `material_resonator` | Add simple material-dependent resonances for wood, metal, glass, stone, cloth and water-like effects. | Bounded resonator/filter primitives; avoid claiming physical simulation. |
| `variation_engine` | Vary repeated footsteps, impacts and movement without breaking event identity. | Seeded parameter variation with per-event reproducibility. |
| `layer_composer` | Mix layers, pan where supported, and preserve headroom. | Bounded block processing and peak checks. |
| `ambience_continuity` | Keep approved environmental beds consistent across adjacent scene intervals. | Explicit bed IDs and timeline overlap rules. |
| `sfx_qc` | Check clipping, silence, duration, sample count, timing and file integrity. | Deterministic signal tests; semantic relevance remains reviewable. |
| `manifest_export` | Export stems and event/source/recipe/QC metadata. | Versioned JSON plus PCM WAV. |

## Candidate-inspired research map (reference only)

The README research map spans procedural Foley, video-conditioned timing, text-to-audio concepts, event tagging, audio slicing/I/O and licensed-source discovery. The original design may study these general methods:
- event-to-acoustic-parameter decomposition;
- layered synthesis and controlled variation;
- alignment of sound events to action evidence and a shared timeline;
- audio event labels as optional QC evidence;
- deterministic file slicing, concatenation and format validation;
- source provenance and license metadata.

No upstream implementation or API is a dependency. The initial renderer uses independently written primitives and does not use downloaded model weights or audio packs.

## Event and recipe contracts

An approved event includes event/scene IDs, start time, optional duration, tolerance, category, description, material/environment hints, intensity, perspective and approval evidence. A rendered result adds recipe version, deterministic seed, layer list, output hash, measured duration, QC result and warnings.

Recipes must be inspectable: each output can be traced to its layers and parameter values. If the event cannot be represented by the current recipe vocabulary, it is returned as unsupported for user/Director review rather than silently approximated.

## Audio format and resource policy

- Use a documented handoff format agreed with AudioMason; the initial baseline is 24 kHz mono PCM16 WAV.
- Render in blocks and cap temporary memory; do not hold long multi-layer scenes as unbounded arrays.
- Use deterministic seeds so a failing render can be reproduced.
- Do not place audio assets or model weights in StorageMason-TS.
- Any future downloaded recording requires exact source, creator, license, attribution and permitted-use evidence before acceptance.
- Temporary assets are cleaned after packaging or failed runs.

## Build order

1. Lock the shared event/timebase and output-manifest contracts.
2. Implement event validation and sample-accurate timeline placement.
3. Implement source primitives and envelope shaping.
4. Implement layered recipes for a small representative set: footsteps, impacts, cloth/object handling and simple ambience.
5. Add deterministic variation, continuity and bounded-memory mixing.
6. Add technical QC, manifests and AudioMason handoff.
7. Evaluate naturalness by listening; do not equate a valid WAV or passing test with production-quality Foley.

## Acceptance gates

- Only Director-approved events render.
- Event placement is reproducible and within its declared timing tolerance.
- Repeated events vary deterministically without becoming identical copies.
- No clipping, corrupt WAVs, unexpected duration or excessive silence.
- CPU-only CI covers contracts, recipes, determinism and export.
- Every output has recipe/seed/provenance/QC metadata.
- Human listening review approves perceptual quality before production use.
