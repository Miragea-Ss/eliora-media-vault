"""Backblaze B2 persistence via Genblaze S3 backend (and plain put fallback)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from genblaze_s3 import S3StorageBackend


def load_b2_config() -> dict[str, str]:
    key_id = os.getenv("B2_KEY_ID", "").strip()
    app_key = os.getenv("B2_APP_KEY", "").strip()
    bucket = os.getenv("B2_BUCKET", "miragea-genmedia-0710").strip()
    region = os.getenv("B2_REGION", "").strip() or None
    return {
        "key_id": key_id,
        "app_key": app_key,
        "bucket": bucket,
        "region": region or "",
    }


def b2_ready() -> bool:
    cfg = load_b2_config()
    return bool(cfg["key_id"] and cfg["app_key"] and cfg["bucket"])


def make_backend() -> S3StorageBackend:
    cfg = load_b2_config()
    if not cfg["key_id"] or not cfg["app_key"]:
        raise RuntimeError("B2_KEY_ID and B2_APP_KEY required in environment / .env")
    kwargs: dict[str, Any] = {
        "bucket": cfg["bucket"],
        "key_id": cfg["key_id"],
        "app_key": cfg["app_key"],
        "preflight": True,
    }
    if cfg["region"]:
        kwargs["region"] = cfg["region"]
    return S3StorageBackend.for_backblaze(**kwargs)


def upload_bytes(backend: S3StorageBackend, key: str, data: bytes, content_type: str) -> str:
    """Put object and return a durable URL when possible."""
    backend.put(key, data, content_type=content_type)
    # Prefer durable/public-style URL helpers
    if hasattr(backend, "get_durable_url"):
        try:
            return backend.get_durable_url(key)
        except Exception:
            pass
    if hasattr(backend, "get_url"):
        try:
            return backend.get_url(key)
        except Exception:
            pass
    return f"b2://{backend.bucket if hasattr(backend, 'bucket') else 'bucket'}/{key}"


def upload_asset_and_manifest(
    image_path: Path,
    manifest_json: str | bytes,
    *,
    prefix: str = "eliora-vault",
) -> dict[str, str]:
    """Upload PNG + provenance JSON to B2. Returns URLs/keys."""
    backend = make_backend()
    stem = image_path.stem
    asset_key = f"{prefix}/assets/{stem}{image_path.suffix}"
    man_key = f"{prefix}/manifests/{stem}.manifest.json"

    asset_bytes = image_path.read_bytes()
    man_bytes = manifest_json if isinstance(manifest_json, bytes) else manifest_json.encode("utf-8")

    asset_url = upload_bytes(backend, asset_key, asset_bytes, "image/png")
    man_url = upload_bytes(backend, man_key, man_bytes, "application/json")

    index_key = f"{prefix}/index/{stem}.json"
    index = {
        "project": "Eliora Media Vault",
        "asset_key": asset_key,
        "manifest_key": man_key,
        "asset_url": asset_url,
        "manifest_url": man_url,
        "local_name": image_path.name,
    }
    upload_bytes(backend, index_key, json.dumps(index, indent=2).encode("utf-8"), "application/json")

    return {
        "asset_key": asset_key,
        "manifest_key": man_key,
        "asset_url": asset_url,
        "manifest_url": man_url,
        "index_key": index_key,
    }
