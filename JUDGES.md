# 60-second judge path

**Public repo:** https://github.com/Miragea-Ss/eliora-media-vault  
**Live vault page:** https://miragea-ss.github.io/eliora/media-vault/

1. Open the vault page — watch embedded demo  
2. Open sample assets in repo: `web/sample_asset.png` + `web/sample_manifest.json`  
3. Clone and run offline (no cloud keys required):

```bash
git clone https://github.com/Miragea-Ss/eliora-media-vault.git
cd eliora-media-vault
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_vault.py --source placeholder --prompt "judge smoke test"
```

4. Confirm CLI prints **`verified: True`** and a `.manifest.json` sidecar next to the PNG  
5. (Optional) Local ComfyUI at `http://127.0.0.1:8188` → `--source comfy`  
6. (Optional) B2 keys in `.env` → `--b2` → objects under `eliora-vault/assets|manifests|index`

## Why this wins

| Criterion | Our answer |
|-----------|------------|
| Genblaze | Real `RunBuilder` + `Manifest.verify()` |
| Backblaze B2 | `S3StorageBackend.for_backblaze` (path ready; keys optional for judges) |
| Local-first | ComfyUI adapter + offline placeholder |
| Reproducible | Public repo + CLI + demo video + samples |
| Product fit | Eliora vault for durable creative assets |
