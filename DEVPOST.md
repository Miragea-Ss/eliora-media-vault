# Devpost — Eliora Media Vault (copy-paste)

**Project name:** Eliora Media Vault — Local Gen → B2 with Genblaze  
**Hackathon:** Backblaze Generative Media Hackathon 2026  
**Deadline:** 2026-08-03 17:00 EDT / 2026-08-04 06:00 JST  

## Tagline

Local-first AI media vault: generate on your GPU, seal with Genblaze, store forever on Backblaze B2.

## Elevator pitch (short)

Creators do not need another disposable screenshot of an API. They need a **durable vault**: images generated on a local machine (ComfyUI / placeholder), every asset sealed with a **Genblaze** hash-verified provenance manifest, then uploaded to **Backblaze B2** under a clear `assets / manifests / index` layout. Built for Miragea · Eliora’s dual-mode philosophy — local-first, optional BYOK, no forced real-name cloud.

## Inspiration

Generative tools produce files that vanish into chat history. Professional creators need:

1. Local control (GPU / ComfyUI)
2. Cryptographic provenance (who/what/when/prompt)
3. Cheap durable storage (B2)

Genblaze + B2 is the stack that makes “vault” real.

## What it does

| Step | Action |
|------|--------|
| 1 | Generate image via **ComfyUI** (if online) or offline placeholder |
| 2 | Build **Genblaze** `Run` + `Manifest` with SHA-256 of the asset |
| 3 | `Manifest.verify()` must pass |
| 4 | Optional: upload asset + sidecar + index JSON to **B2** via `genblaze-s3` |
| 5 | Static vault page + demo video for judges |

## How we built it

- Python 3.11+ · `genblaze-core` · `genblaze-s3` · Pillow · python-dotenv  
- ComfyUI HTTP adapter (`/prompt`, `/history`, `/view`) for real local gen  
- CLI: `python scripts/run_vault.py [--source auto|comfy|placeholder|file] [--b2]`  
- Demo MP4 under `demo/` and `web/demo.mp4`  
- Live explainer: https://miragea-ss.github.io/eliora/media-vault/

## Challenges

- Keeping the path **judge-reproducible without cloud gen keys**  
- Mapping diverse ComfyUI checkpoints safely (skip music / non-image packages)  
- Separating secrets (`.env`) from public repo  

## Accomplishments

- End-to-end **verified Genblaze manifests** on real local runs  
- **ComfyUI live path** on RTX-class hardware  
- Commercial-style demo cut (not a wall of subtitles)  
- Aligns with Eliora Infinite Canvas / local-first product  

## What we learned

Provenance is the product. Storage without verify is just a folder. Genblaze makes “I ran this” into something checkable.

## What's next

1. Public GitHub repo URL on Devpost (star Genblaze)  
2. Fill B2 App Key → live `run_vault.py --b2` proof  
3. FastAPI vault browser over B2 index  
4. Infinite Canvas node: “Send to Vault”  
5. Optional BYOK (OpenAI / GMI) behind the same sink  

## Built with

Python, Genblaze, Backblaze B2, ComfyUI, Pillow, GitHub Pages, Miragea · Eliora

## Try it

```bash
pip install -r requirements.txt
python scripts/run_vault.py --source auto --prompt "your idea"
# with B2 keys in .env:
python scripts/run_vault.py --b2 --source comfy
```

## Demo links

- **GitHub (public):** https://github.com/Miragea-Ss/eliora-media-vault  
- **App / vault page:** https://miragea-ss.github.io/eliora/media-vault/  
- **Canvas:** https://miragea-ss.github.io/eliora/infinite-canvas.html  
- **Video:** `demo/eliora-media-vault-demo.mp4` (also `web/demo.mp4`)  
- **Devpost draft:** https://devpost.com/software/eliora-media-vault-local-gen-b2-with-genblaze  

## Contact

miragea.ss.studio@gmail.com · eliora.studio@outlook.com
