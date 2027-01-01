"""Generate a candidate MOSS-SoundEffect v2 clip on a compatible CUDA host."""
from __future__ import annotations

import argparse
from pathlib import Path

from sfxmason.candidates import MossSoundEffectAdapter


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--seconds", type=float, default=5.0)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model-id", default="OpenMOSS-Team/MOSS-SoundEffect-v2.0")
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--cfg-scale", type=float, default=4.0)
    args = parser.parse_args()

    adapter = MossSoundEffectAdapter(
        args.model_id,
        device=args.device,
        num_inference_steps=args.steps,
        cfg_scale=args.cfg_scale,
    )
    result = adapter.generate(args.prompt, args.seconds, args.output)
    print(
        f"candidate={result.candidate} sample_rate={result.sample_rate} "
        f"channels={result.channels} duration_seconds={result.duration_seconds:.3f} "
        f"output={result.output_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
