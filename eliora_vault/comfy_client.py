# -*- coding: utf-8 -*-
"""ComfyUI local adapter for Eliora Media Vault.

Uses the live local ComfyUI HTTP API (default 127.0.0.1:8188).
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_BASE = "http://127.0.0.1:8188"


def _get(url: str, timeout: float = 10.0) -> Any:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _post(url: str, payload: dict, timeout: float = 30.0) -> Any:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def comfy_alive(base: str = DEFAULT_BASE) -> bool:
    try:
        _get(f"{base.rstrip('/')}/system_stats", timeout=2.0)
        return True
    except Exception:
        return False


def pick_checkpoint(base: str = DEFAULT_BASE) -> str | None:
    """Prefer SDXL/IL realistic; skip music / non-image packages when possible."""
    try:
        info = _get(f"{base.rstrip('/')}/object_info/CheckpointLoaderSimple", timeout=15.0)
        names = info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
    except Exception:
        return None
    if not names:
        return None
    skip = ("ace-step", "music", "vocoder", "umt5", "hunyuan")
    preferred = [
        n
        for n in names
        if any(k in n.lower() for k in ("sdxl", "ilxl", "realistic", "juggernaut", "epicrealism", "krea"))
        and not any(s in n.lower() for s in skip)
    ]
    if preferred:
        return preferred[0]
    generic = [
        n
        for n in names
        if n.endswith(".safetensors")
        and "\\" not in n
        and "/" not in n
        and not any(s in n.lower() for s in skip)
    ]
    return generic[0] if generic else names[0]


def build_txt2img_workflow(
    prompt: str,
    *,
    ckpt: str,
    seed: int,
    width: int = 1024,
    height: int = 576,
) -> dict:
    neg = "blurry, low quality, watermark, text overlay, deformed, ugly"
    return {
        "3": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": 20,
                "cfg": 6.5,
                "sampler_name": "euler",
                "scheduler": "normal",
                "denoise": 1.0,
                "model": ["4", 0],
                "positive": ["6", 0],
                "negative": ["7", 0],
                "latent_image": ["5", 0],
            },
        },
        "4": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": ckpt},
        },
        "5": {
            "class_type": "EmptyLatentImage",
            "inputs": {"width": width, "height": height, "batch_size": 1},
        },
        "6": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": prompt, "clip": ["4", 1]},
        },
        "7": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": neg, "clip": ["4", 1]},
        },
        "8": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["3", 0], "vae": ["4", 2]},
        },
        "9": {
            "class_type": "SaveImage",
            "inputs": {"filename_prefix": "eliora_vault", "images": ["8", 0]},
        },
    }


def queue_and_wait(
    prompt: str,
    *,
    base: str = DEFAULT_BASE,
    seed: int = 42,
    timeout_s: float = 300.0,
    out_dir: Path | None = None,
) -> tuple[Path, dict[str, Any]]:
    """Queue txt2img on local ComfyUI; return (local_png_path, meta)."""
    base = base.rstrip("/")
    if not comfy_alive(base):
        raise RuntimeError(f"ComfyUI not reachable at {base}")

    ckpt = pick_checkpoint(base)
    if not ckpt:
        raise RuntimeError("No CheckpointLoaderSimple models found in ComfyUI")

    workflow = build_txt2img_workflow(prompt, ckpt=ckpt, seed=seed)
    client_id = f"eliora-vault-{seed}"
    queued = _post(f"{base}/prompt", {"prompt": workflow, "client_id": client_id})
    prompt_id = queued.get("prompt_id")
    if not prompt_id:
        raise RuntimeError(f"ComfyUI queue failed: {queued}")

    deadline = time.time() + timeout_s
    history_item = None
    while time.time() < deadline:
        try:
            hist = _get(f"{base}/history/{prompt_id}", timeout=10.0)
        except Exception:
            time.sleep(1.0)
            continue
        if prompt_id in hist and (hist[prompt_id].get("outputs") or hist[prompt_id].get("status")):
            status = hist[prompt_id].get("status") or {}
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI error: {status}")
            if hist[prompt_id].get("outputs"):
                history_item = hist[prompt_id]
                break
        time.sleep(1.0)
    else:
        raise TimeoutError(f"ComfyUI job timed out after {timeout_s}s (prompt_id={prompt_id})")

    outputs = history_item.get("outputs") or {}
    image_meta = None
    for node_out in outputs.values():
        imgs = node_out.get("images") or []
        if imgs:
            image_meta = imgs[0]
            break
    if not image_meta:
        raise RuntimeError(f"ComfyUI finished without images: {outputs}")

    filename = image_meta["filename"]
    subfolder = image_meta.get("subfolder", "")
    ftype = image_meta.get("type", "output")
    view_url = (
        f"{base}/view?filename={urllib.parse.quote(filename)}"
        f"&subfolder={urllib.parse.quote(subfolder)}&type={urllib.parse.quote(ftype)}"
    )
    with urllib.request.urlopen(view_url, timeout=120) as resp:
        raw = resp.read()

    out = out_dir or Path("output")
    out.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(raw).hexdigest()[:12]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = out / f"eliora_comfy_{stamp}_{digest}.png"
    dest.write_bytes(raw)

    meta = {
        "provider": "comfyui-local",
        "model": ckpt,
        "prompt_id": prompt_id,
        "seed": seed,
        "comfy_url": base,
        "source_filename": filename,
    }
    return dest, meta
