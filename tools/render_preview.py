"""Generate a short, explicitly non-production CPU draft and handoff manifest."""
from pathlib import Path

from src.sfxmason_ts.contracts import SoundEvent
from src.sfxmason_ts.procedural import ProceduralSfxRenderer
from src.sfxmason_ts.manifest import write_sfx_manifest


def main() -> None:
    output_dir = Path("preview-output")
    output = output_dir / "sfx-procedural-draft.wav"
    event = SoundEvent(
        "review-ambience-01", "review-scene", "soft rain and distant wind",
        "ambience", 0, True, duration_ms=5000, intensity=0.55,
        variation_seed=20270102,
    )
    draft = ProceduralSfxRenderer().render_draft(event, output)
    manifest = write_sfx_manifest(event, draft, output_dir / "sfx-manifest.json")
    print(f"draft={draft.path} duration_ms={draft.duration_ms} sha256={draft.sha256}")
    print(f"technical_qc={draft.qc.passed} status={draft.status}")
    print(f"manifest={manifest}")


if __name__ == "__main__":
    main()
