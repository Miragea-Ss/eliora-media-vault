"""End-to-end vault pipeline: local gen / ComfyUI → Genblaze manifest → optional B2."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv

from .b2_sink import b2_ready, upload_asset_and_manifest
from .comfy_client import comfy_alive, queue_and_wait
from .local_gen import generate_placeholder
from .provenance import build_image_manifest, write_manifest_sidecar


def run_pipeline(
    prompt: str,
    *,
    seed: int = 42,
    out_dir: Path | None = None,
    upload_b2: bool = False,
    source: str = "auto",
    file: Path | None = None,
    comfy_url: str = "http://127.0.0.1:8188",
) -> dict:
    """source: auto | placeholder | comfy | file"""
    out = out_dir or Path("output")
    out.mkdir(parents=True, exist_ok=True)

    provider = "local"
    model = "eliora-placeholder-v1"
    extra_params: dict = {
        "pipeline": "local-gen → genblaze-manifest → b2-vault",
        "width": 1024,
        "height": 576,
        "mode": "local-first",
    }

    if source == "auto":
        source = "comfy" if comfy_alive(comfy_url) else "placeholder"

    if file is not None:
        source = "file"

    if source == "file":
        if not file or not file.exists():
            raise FileNotFoundError(f"--file not found: {file}")
        dest = out / file.name
        if file.resolve() != dest.resolve():
            shutil.copy2(file, dest)
        image_path = dest
        provider = "ingest"
        model = "user-file"
        extra_params["mode"] = "file-ingest"
    elif source == "comfy":
        image_path, cmeta = queue_and_wait(
            prompt, base=comfy_url, seed=seed, out_dir=out
        )
        provider = "comfyui-local"
        model = cmeta.get("model", "comfyui")
        extra_params.update(
            {
                "mode": "comfyui-local",
                "comfy_prompt_id": cmeta.get("prompt_id"),
                "comfy_url": cmeta.get("comfy_url"),
            }
        )
    else:
        image_path = generate_placeholder(prompt, out, seed=seed)

    run, manifest = build_image_manifest(
        image_path,
        prompt=prompt,
        provider=provider,
        model=model,
        seed=seed,
        params=extra_params,
    )
    verified = bool(manifest.verify())
    sidecar = write_manifest_sidecar(manifest, image_path)

    if hasattr(manifest, "to_canonical_json"):
        man_text = manifest.to_canonical_json()
        if isinstance(man_text, bytes):
            man_text = man_text.decode("utf-8")
    else:
        man_text = json.dumps({"canonical_hash": manifest.canonical_hash}, indent=2)

    result = {
        "ok": verified,
        "prompt": prompt,
        "source": source,
        "provider": provider,
        "model": model,
        "image_path": str(image_path.resolve()),
        "manifest_path": str(sidecar.resolve()),
        "run_id": getattr(run, "run_id", None),
        "canonical_hash": manifest.canonical_hash,
        "verified": verified,
        "b2": None,
    }

    if upload_b2:
        if not b2_ready():
            result["b2_error"] = "B2 credentials missing (set B2_KEY_ID, B2_APP_KEY, B2_BUCKET)"
        else:
            result["b2"] = upload_asset_and_manifest(image_path, man_text)

    return result


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Eliora Media Vault — Local Gen → Genblaze → B2",
    )
    parser.add_argument(
        "--prompt",
        default="Miragea north-star: local-first creative vault with durable provenance",
        help="Generation prompt (encoded into placeholder + manifest)",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument(
        "--b2",
        action="store_true",
        help="Upload asset + manifest to Backblaze B2",
    )
    parser.add_argument(
        "--source",
        choices=("auto", "placeholder", "comfy", "file"),
        default="auto",
        help="auto=ComfyUI if alive else placeholder; comfy=force local ComfyUI",
    )
    parser.add_argument("--file", type=Path, default=None, help="Ingest existing image into vault")
    parser.add_argument("--comfy-url", default="http://127.0.0.1:8188")
    args = parser.parse_args(argv)

    print("=== Eliora Media Vault ===")
    print(f"prompt: {args.prompt}")
    print(f"seed:   {args.seed}")
    print(f"source: {args.source} (comfy_alive={comfy_alive(args.comfy_url)})")
    print(f"b2:     {args.b2} (ready={b2_ready()})")

    try:
        result = run_pipeline(
            args.prompt,
            seed=args.seed,
            out_dir=args.out,
            upload_b2=args.b2,
            source=args.source,
            file=args.file,
            comfy_url=args.comfy_url,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"source:    {result.get('source')}")
    print(f"provider:  {result.get('provider')}")
    print(f"model:     {result.get('model')}")
    print(f"image:     {result['image_path']}")
    print(f"manifest:  {result['manifest_path']}")
    print(f"run_id:    {result['run_id']}")
    print(f"hash:      {result['canonical_hash']}")
    print(f"verified:  {result['verified']}")
    if result.get("b2_error"):
        print(f"b2_error:  {result['b2_error']}")
        return 2
    if result.get("b2"):
        print("b2 upload:")
        for k, v in result["b2"].items():
            print(f"  {k}: {v}")

    return 0 if result["verified"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
