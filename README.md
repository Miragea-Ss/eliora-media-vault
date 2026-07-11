# Eliora Media Vault — Local Gen → B2 with Genblaze

**Backblaze Generative Media Hackathon 2026**  
Local-first creative media vault: generate on your machine (**ComfyUI** or offline placeholder), attach **Genblaze provenance**, store durably on **Backblaze B2**.

| | |
|---|---|
| **GitHub** | https://github.com/Miragea-Ss/eliora-media-vault **(public)** |
| **Devpost** | [Eliora Media Vault](https://devpost.com/software/eliora-media-vault-local-gen-b2-with-genblaze) (draft → Submit) |
| **Hackathon** | https://backblaze-generative-media.devpost.com/ |
| **Deadline** | 2026-08-03 17:00 EDT (2026-08-04 06:00 JST) |
| **B2 bucket** | `miragea-genmedia-0710` |
| **Vault page** | https://miragea-ss.github.io/eliora/media-vault/ |
| **Canvas** | https://miragea-ss.github.io/eliora/infinite-canvas.html |
| **Judge path** | [JUDGES.md](./JUDGES.md) · [DEVPOST.md](./DEVPOST.md) |

## Why this exists

Creators need a **durable vault**, not one-shot API screenshots:

1. **Local-first** — ComfyUI / local GPU / offline path (no forced real-name cloud)
2. **Genblaze** — every asset gets a hash-verified provenance manifest
3. **Backblaze B2** — durable object storage for assets + manifests + index

Miragea · Eliora north star: anonymity-friendly, dual-mode (local + optional BYOK), JA/EN ready.

## Architecture

```
[ ComfyUI 127.0.0.1:8188  |  offline placeholder  |  file ingest ]
              │
              ▼
     Genblaze Manifest (SHA-256 verified · Manifest.verify()=True)
              │
              ▼
     Backblaze B2  (eliora-vault/assets + manifests + index)
              │
              ▼
     Eliora Infinite Canvas / Vault UI
```

## Quick start

```bash
# Python 3.11+
py -3.13 -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Auto: ComfyUI if alive, else placeholder
python scripts/run_vault.py --prompt "coastal city at golden hour"

# Force offline placeholder (no GPU)
python scripts/run_vault.py --source placeholder --prompt "smoke test"

# Force local ComfyUI (requires http://127.0.0.1:8188)
python scripts/run_vault.py --source comfy --prompt "cyberpunk glass vault"

# Ingest an existing image
python scripts/run_vault.py --file path\to\image.png --prompt "caption for provenance"

# With B2 upload (needs .env — never commit keys)
copy .env.example .env
# fill B2_KEY_ID, B2_APP_KEY, B2_BUCKET
python scripts/run_vault.py --b2 --source comfy --prompt "durable vault frame"
```

Outputs under `output/`:

- `eliora_*.png` or `eliora_comfy_*.png` — asset
- `*.manifest.json` — Genblaze provenance sidecar
- On `--b2`: keys under `eliora-vault/assets|manifests|index/`

### Live proof (ComfyUI, 2026-07-11)

```text
source:    comfy
provider:  comfyui-local
verified:  True
run_id:    1cc1cd90-9273-4ce4-b949-48b5059118ec
hash:      4e6097a00d80f62571ade0786557bf9288460ae9af5347b580e3905a154fec1d
```

### Smoke proof (placeholder, MSI_Z890 · G:\grok, 2026-07-11)

```text
source:    placeholder
provider:  local
verified:  True
run_id:    b877f619-f404-4fa2-9280-bb708ed277da
hash:      3df74facddc9a6cb359590be749b57ae09c6ce9a9a94f74594defd24c2eccd0b
```

Sample files for judges: `web/sample_asset.png` + `web/sample_manifest.json`

## Environment

```env
B2_KEY_ID=
B2_APP_KEY=
B2_BUCKET=miragea-genmedia-0710
# optional: B2_REGION=us-west-004
```

Never commit `.env`.

## Project layout

```
eliora_vault/
  local_gen.py      # offline placeholder
  comfy_client.py   # local ComfyUI HTTP adapter
  provenance.py     # Genblaze Run + Manifest
  b2_sink.py        # B2 via genblaze-s3
  pipeline.py       # CLI glue
scripts/run_vault.py
web/                # static vault explainer + demo.mp4
demo/               # source demo cut
DEVPOST.md  JUDGES.md  LICENSE
```

## Hackathon checklist

- [x] Uses **Genblaze** (`genblaze-core` Manifest / RunBuilder)
- [x] Uses **Backblaze B2** path (`genblaze-s3` S3StorageBackend.for_backblaze)
- [x] Setup instructions in this README
- [x] Short EN demo video (`demo/eliora-media-vault-demo.mp4`)
- [x] Live static demo URL (media-vault page)
- [x] Real **ComfyUI** generation path verified on local GPU
- [x] Public GitHub repo: https://github.com/Miragea-Ss/eliora-media-vault
- [ ] Star Genblaze + paste repo URL on Devpost + **Submit**
- [ ] Live B2 upload with App Key in `.env`（optional strength）
- [ ] Final Devpost **Submit**

## Roadmap

1. ~~ComfyUI adapter~~ (done: `--source comfy`)
2. FastAPI mini vault browser (list B2 index + verify)
3. Eliora Infinite Canvas node: “Send to Vault”
4. Optional BYOK (OpenAI / GMI) behind the same Genblaze sink

## Team

- Miragea · Eliora — `miragea.ss.studio@gmail.com` / `eliora.studio@outlook.com`
- Solo submission (Grok as build partner)

## License

MIT for this sample app. Genblaze is MIT (Backblaze Labs).
