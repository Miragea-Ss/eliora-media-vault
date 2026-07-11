# 60-second judge path

1. Open https://miragea-ss.github.io/eliora/media-vault/  
2. Watch the demo video on the page  
3. Clone this repo → `pip install -r requirements.txt`  
4. Run:

```bash
python scripts/run_vault.py --source placeholder --prompt "judge smoke test"
```

5. Confirm CLI prints `verified: True` and a `.manifest.json` sidecar  
6. (Optional, if ComfyUI is local) `--source comfy` for real GPU gen  
7. (Optional, with B2 keys) `--b2` uploads to `eliora-vault/assets|manifests|index`

## Why this wins

| Criterion | Our answer |
|-----------|------------|
| Genblaze | Real `RunBuilder` + `Manifest.verify()` |
| Backblaze B2 | `S3StorageBackend.for_backblaze` |
| Local-first | ComfyUI adapter + offline placeholder |
| Reproducible | README + CLI + demo video |
| Product fit | Eliora vault for durable creative assets |
