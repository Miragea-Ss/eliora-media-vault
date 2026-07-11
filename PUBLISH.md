# 公開リポ作成（P0 · ユーザー数分 · 勝つために必須）

**このPCの作業パス:** `G:\grok\backblaze-genmedia-hack-2026-07-10`  
（別PCでは `H:\Grok\backblaze-genmedia-hack-2026-07-10`）

`gh` はインストール済み。**GitHub ログインだけ**必要です。

## 現状（2026-07-11 · このPC）

- [x] ComfyUI 実生成 + Genblaze verify（過去 run + sample）
- [x] Placeholder smoke このPCで `verified: True`
- [x] Demo video + vault page live
- [x] JUDGES / DEVPOST / LICENSE / README
- [x] git 初期化準備（下記）
- [x] **Public repo:** https://github.com/Miragea-Ss/eliora-media-vault
- [ ] B2 live（要 `.env` キー · 任意だが審査強化）
- [ ] Devpost Submit

---

## 1. ログイン（あなた · 1回 · ブラウザ）

新しい PowerShell で:

```powershell
gh auth login
```

選ぶもの: **GitHub.com** → **HTTPS** → **Login with browser**  
終わったら: `gh auth status` で Logged in を確認。

## 2. 公開リポ作成 + push（auth 後 · Grok またはあなた）

```powershell
cd G:\grok\backblaze-genmedia-hack-2026-07-10
gh repo create Miragea-Ss/eliora-media-vault --public --source=. --remote=origin --push --description "Local-first AI media vault: ComfyUI/local gen to Genblaze provenance to Backblaze B2"
```

org が違う / 個人アカウントのみの場合:

```powershell
gh repo create eliora-media-vault --public --source=. --remote=origin --push
```

作成後 URL 例: `https://github.com/Miragea-Ss/eliora-media-vault`

## 3. Genblaze を star（提出チェックリスト）

https://github.com/backblaze-labs/genblaze → **Star**

## 4. Devpost に貼る

| Field | Value |
|-------|-------|
| GitHub URL | 上で作った公開 URL |
| App URL | https://miragea-ss.github.io/eliora/media-vault/ |
| Video | `demo/eliora-media-vault-demo.mp4` を Devpost に UP |
| 本文 | `DEVPOST.md` をコピペ |

Draft: https://devpost.com/software/eliora-media-vault-local-gen-b2-with-genblaze

## 5. B2 実アップロード（App Key があるとき · 任意）

```powershell
cd G:\grok\backblaze-genmedia-hack-2026-07-10
copy .env.example .env
# 編集: B2_KEY_ID / B2_APP_KEY / B2_BUCKET=miragea-genmedia-0710
.\.venv\Scripts\python.exe scripts\run_vault.py --b2 --source placeholder --prompt "judge B2 proof"
# Comfy 起動中なら:
# .\.venv\Scripts\python.exe scripts\run_vault.py --b2 --source comfy --prompt "judge B2 proof"
```

---

## エージェント側（auth 後すぐ）

1. `git add` / commit 済みなら `gh repo create ... --push`
2. README に最終 repo URL を固定
3. DEVPOST.md の GitHub 行を更新
4. （`.env` あれば）B2 証明 run のログを README に追記（キーは書かない）
