"""Local-first media generation stubs for the vault MVP.

Real creators can swap this for ComfyUI / llama.cpp / local FLUX.
Here we produce a deterministic placeholder image so the Genblaze → B2
path can be proven without paid cloud generation keys.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def generate_placeholder(
    prompt: str,
    out_dir: Path,
    *,
    width: int = 1024,
    height: int = 576,
    seed: int = 42,
) -> Path:
    """Create a branded PNG that encodes the prompt hash (offline, no API)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{seed}:{prompt}".encode("utf-8")).hexdigest()[:12]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = out_dir / f"eliora_{stamp}_{digest}.png"

    # Deterministic palette from prompt hash
    r = int(digest[0:2], 16)
    g = int(digest[2:4], 16)
    b = int(digest[4:6], 16)
    img = Image.new("RGB", (width, height), (8, 10, 18))
    draw = ImageDraw.Draw(img)

    # Soft gradient blocks
    for i in range(0, width, 64):
        shade = (
            (r + i // 8) % 180 + 40,
            (g + i // 10) % 160 + 30,
            (b + i // 6) % 200 + 40,
        )
        draw.rectangle([i, 0, i + 64, height], fill=shade)

    # Dark panel for text
    draw.rectangle([40, height // 3 - 40, width - 40, height // 3 + 160], fill=(6, 8, 14, 255))
    try:
        font = ImageFont.truetype("arial.ttf", 28)
        small = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
        small = font

    title = "Eliora Media Vault"
    draw.text((60, height // 3 - 20), title, fill=(120, 255, 230), font=font)
    preview = (prompt[:72] + "…") if len(prompt) > 72 else prompt
    draw.text((60, height // 3 + 30), f"prompt: {preview}", fill=(220, 230, 255), font=small)
    draw.text((60, height // 3 + 60), f"seed={seed}  local-first  ·  Genblaze ready", fill=(160, 180, 200), font=small)
    draw.text((60, height // 3 + 90), f"sha-ready · {digest}", fill=(100, 160, 255), font=small)
    draw.text((60, height // 3 + 120), "Miragea · Eliora  ·  no forced real-name cloud", fill=(140, 140, 160), font=small)

    img.save(path, format="PNG")
    return path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()
