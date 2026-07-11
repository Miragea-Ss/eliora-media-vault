"""Build and verify Genblaze manifests for vault assets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from genblaze_core import Manifest, Modality, RunBuilder, StepBuilder, StepStatus

from .local_gen import sha256_file


def build_image_manifest(
    image_path: Path,
    *,
    prompt: str,
    provider: str = "local",
    model: str = "eliora-placeholder-v1",
    seed: int = 42,
    params: dict[str, Any] | None = None,
    run_name: str = "eliora-media-vault",
) -> tuple[Any, Manifest]:
    """Attach Genblaze provenance to a local image file."""
    digest = sha256_file(image_path)
    uri = image_path.resolve().as_uri()
    step = (
        StepBuilder(provider, model)
        .prompt(prompt)
        .modality(Modality.IMAGE)
        .params(**(params or {"source": "local-first"}))
        .seed(seed)
        .status(StepStatus.SUCCEEDED)
        .asset(uri, "image/png", sha256=digest)
        .meta(project="Eliora Media Vault", brand="Miragea · Eliora")
        .build()
    )
    run = RunBuilder(run_name).add_step(step).build()
    manifest = Manifest.from_run(run)
    return run, manifest


def write_manifest_sidecar(manifest: Manifest, image_path: Path) -> Path:
    """Write <image>.manifest.json next to the asset."""
    out = image_path.with_suffix(image_path.suffix + ".manifest.json")
    # Prefer canonical JSON if available
    if hasattr(manifest, "to_canonical_json"):
        text = manifest.to_canonical_json()
        out.write_text(text if isinstance(text, str) else text.decode("utf-8"), encoding="utf-8")
    else:
        out.write_text(json.dumps(manifest.model_dump(), indent=2), encoding="utf-8")
    return out
