#!/usr/bin/env python3
"""Commercial-style demo for Backblaze Gen Media Hackathon.

Less subtitle walls. More scenes, energy, B2/Genblaze product feel.
"""

from __future__ import annotations

import asyncio
import math
import random
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo"
FRAMES = OUT / "frames"
FFMPEG = Path(r"D:\ffmpeg\bin\ffmpeg.exe")

W, H = 1280, 720
FPS = 30

# Palette — cyber vault / B2 energy
BG = (5, 7, 12)
CYAN = (94, 240, 208)
MAGENTA = (255, 77, 154)
ORANGE = (255, 140, 60)  # Backblaze-ish heat
WHITE = (245, 248, 255)
MUTED = (150, 165, 190)
BLUE = (90, 160, 255)

VOICE = "en-US-AndrewMultilingualNeural"
VOICE_RATE = "-5%"

# Short commercial VO — not reading every on-screen word
NARRATION = (
    "Your creative fire is local. "
    "Your vault should be infinite. "
    "Eliora Media Vault — generate on your machine, "
    "seal every frame with Genblaze provenance, "
    "and lock it into Backblaze B two. "
    "Durable. Cheap. Built for makers who ship. "
    "Local first. Cloud when you choose. "
    "This is the vault Backblaze was waiting for."
)


def font(size: int) -> ImageFont.ImageFont:
    for name in (
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "arial.ttf",
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease(t: float) -> float:
    # smoothstep
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def base_canvas(seed: int = 0) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    # deep gradient wash
    for y in range(H):
        t = y / H
        r = int(lerp(5, 18, t))
        g = int(lerp(7, 14, t))
        b = int(lerp(14, 28, t))
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # soft nebula blobs
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for _ in range(6):
        cx, cy = rnd.randint(0, W), rnd.randint(0, H)
        rad = rnd.randint(120, 280)
        col = rnd.choice(
            [
                (94, 240, 208, 28),
                (255, 77, 154, 22),
                (255, 140, 60, 20),
                (90, 160, 255, 24),
            ]
        )
        od.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
    overlay = overlay.filter(ImageFilter.GaussianBlur(48))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    return img


def draw_grid(d: ImageDraw.ImageDraw, phase: float, alpha: int = 40) -> None:
    step = 48
    ox = int((phase * 40) % step)
    for x in range(-step + ox, W + step, step):
        d.line([(x, 0), (x, H)], fill=(40, 55, 80))
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=(30, 42, 62))


def draw_particle_stream(d: ImageDraw.ImageDraw, t: float, color: tuple[int, int, int]) -> None:
    for i in range(36):
        px = int(((i * 97 + t * 420) % (W + 80)) - 40)
        py = int(80 + (i * 47) % (H - 160) + 20 * math.sin(t * 3 + i))
        size = 2 + (i % 4)
        d.ellipse([px, py, px + size, py + size], fill=color)


def scene_hook(t: float) -> Image.Image:
    """Opening energy — makers fire."""
    img = base_canvas(1)
    d = ImageDraw.Draw(img)
    draw_grid(d, t)
    draw_particle_stream(d, t, CYAN)
    # big single line — commercial hook
    title = "CREATE LOCAL."
    sub = "VAULT FOREVER."
    pulse = 0.85 + 0.15 * math.sin(t * 6)
    d.text((70, 220), title, fill=WHITE, font=font(72))
    d.text((70, 320), sub, fill=tuple(int(c * pulse) for c in CYAN), font=font(72))
    d.text((74, 430), "Eliora · Media Vault", fill=MUTED, font=font(28))
    # flame accent bar
    d.rectangle([70, 500, 70 + int(280 + 80 * math.sin(t * 4)), 508], fill=ORANGE)
    return img


def scene_problem(t: float) -> Image.Image:
    img = base_canvas(2)
    d = ImageDraw.Draw(img)
    # broken scatter boxes
    for i in range(8):
        x = 100 + i * 130 + int(18 * math.sin(t * 5 + i))
        y = 180 + (i % 3) * 110 + int(12 * math.cos(t * 4 + i))
        d.rounded_rectangle([x, y, x + 90, y + 70], radius=8, outline=MUTED, width=2)
        d.text((x + 18, y + 22), "?", fill=MUTED, font=font(28))
    d.text((70, 80), "Files scatter.", fill=WHITE, font=font(56))
    d.text((70, 560), "No proof. No home.", fill=MAGENTA, font=font(36))
    return img


def scene_pipeline(t: float) -> Image.Image:
    img = base_canvas(3)
    d = ImageDraw.Draw(img)
    stages = [
        ("LOCAL GEN", CYAN),
        ("GENBLAZE", MAGENTA),
        ("B2 VAULT", ORANGE),
    ]
    # progress through stages
    progress = (t % 1.0) * 3
    for i, (label, col) in enumerate(stages):
        x0 = 90 + i * 380
        y0 = 260
        active = progress >= i
        fill = (*col, ) if active else (50, 55, 70)
        d.rounded_rectangle([x0, y0, x0 + 280, y0 + 120], radius=16, outline=col if active else (60, 70, 90), width=3)
        d.text((x0 + 28, y0 + 38), label, fill=fill if active else MUTED, font=font(32))
        if i < 2:
            ax = x0 + 290
            d.polygon([(ax, y0 + 50), (ax + 40, y0 + 60), (ax, y0 + 70)], fill=col if progress > i + 0.3 else (60, 70, 90))
    d.text((90, 120), "One path.", fill=WHITE, font=font(48))
    d.text((90, 480), "Provenance sealed. Storage durable.", fill=MUTED, font=font(28))
    return img


def scene_b2_hero(t: float) -> Image.Image:
    """Celebrate Backblaze B2 — campaign energy."""
    img = base_canvas(4)
    d = ImageDraw.Draw(img)
    # vault hex feel
    cx, cy = W // 2, H // 2 + 20
    for ring in range(5, 0, -1):
        rad = 40 + ring * 48 + int(8 * math.sin(t * 3 + ring))
        col = ORANGE if ring % 2 else CYAN
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=col, width=2)
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(18, 22, 32), outline=ORANGE, width=4)
    d.text((cx - 36, cy - 22), "B2", fill=ORANGE, font=font(48))
    d.text((70, 70), "BACKBLAZE B2", fill=ORANGE, font=font(42))
    d.text((70, 130), "The durable home for generative media.", fill=WHITE, font=font(30))
    # orbit dots
    for i in range(12):
        ang = t * 2.2 + i * (math.pi * 2 / 12)
        r = 210 + 10 * math.sin(t * 4 + i)
        x = int(cx + r * math.cos(ang))
        y = int(cy + r * math.sin(ang) * 0.55)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=CYAN)
    return img


def scene_genblaze(t: float) -> Image.Image:
    img = base_canvas(5)
    d = ImageDraw.Draw(img)
    d.text((70, 100), "GENBLAZE", fill=MAGENTA, font=font(48))
    d.text((70, 170), "Every output. Proven.", fill=WHITE, font=font(40))
    # fake hash lines scrolling
    for i in range(6):
        y = 280 + i * 48
        shift = int((t * 200 + i * 40) % 40)
        h = f"sha256  {''.join(random.Random(i + int(t * 4)).choices('0123456789abcdef', k=18))}…"
        d.text((70 + shift, y), h, fill=MUTED if i % 2 else CYAN, font=font(22))
    d.rounded_rectangle([70, 580, 420, 640], radius=10, fill=(20, 80, 50))
    d.text((100, 592), "Manifest.verify()  ✓", fill=CYAN, font=font(26))
    return img


def scene_cta(t: float) -> Image.Image:
    img = base_canvas(6)
    d = ImageDraw.Draw(img)
    pulse = 0.9 + 0.1 * math.sin(t * 5)
    d.text((70, 200), "ELIORA MEDIA VAULT", fill=WHITE, font=font(48))
    d.text((70, 280), "Local fire. Cloud vault.", fill=tuple(int(c * pulse) for c in CYAN), font=font(40))
    d.text((70, 360), "Built on Genblaze + Backblaze B2", fill=MUTED, font=font(28))
    d.rounded_rectangle([70, 460, 520, 530], radius=12, outline=ORANGE, width=3)
    d.text((100, 478), "Hack the future of media storage", fill=ORANGE, font=font(24))
    d.text((70, 640), "Miragea · Eliora", fill=MUTED, font=font(22))
    return img


# (name, seconds, render_fn)
SCENES = [
    ("hook", 3.2, scene_hook),
    ("problem", 2.8, scene_problem),
    ("pipeline", 3.4, scene_pipeline),
    ("b2", 4.0, scene_b2_hero),
    ("genblaze", 3.4, scene_genblaze),
    ("cta", 3.6, scene_cta),
]


def render_frames() -> list[Path]:
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)
    paths: list[Path] = []
    idx = 0
    for name, duration, fn in SCENES:
        n = max(1, int(duration * FPS))
        for i in range(n):
            t = i / max(1, n - 1)
            frame = fn(t)
            path = FRAMES / f"f_{idx:05d}.png"
            frame.save(path, optimize=True)
            paths.append(path)
            idx += 1
        print(f"  scene {name}: {n} frames")
    return paths


def make_music(path: Path, duration: float) -> None:
    """Simple upbeat synth bed (no external assets)."""
    sr = 44100
    n = int(sr * duration)
    buf = array("h")
    # chord progression vibe
    roots = [110.0, 130.81, 146.83, 164.81, 146.83, 130.81]
    for i in range(n):
        t = i / sr
        # switch chord every ~1.6s
        root = roots[int(t / 1.6) % len(roots)]
        # kick-ish pulse
        beat = 1.0 if (t % 0.5) < 0.05 else 0.0
        kick = beat * 8000 * math.exp(-((t % 0.5) * 30))
        # bass
        bass = 4200 * math.sin(2 * math.pi * root * t)
        # arpeggio
        arp_note = root * (2 ** ((int(t * 8) % 4) / 12))
        arp = 1800 * math.sin(2 * math.pi * arp_note * t) * (0.4 + 0.6 * math.sin(t * 2))
        # high shimmer
        shim = 900 * math.sin(2 * math.pi * root * 4 * t + math.sin(t * 3))
        # soft envelope
        env = min(1.0, t * 3) * min(1.0, max(0.0, (duration - t) * 2))
        sample = (kick + bass * 0.35 + arp * 0.4 + shim * 0.25) * env * 0.22
        # clamp
        sample = max(-32767, min(32767, int(sample)))
        buf.append(sample)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(buf.tobytes())


async def make_voice(path: Path) -> bool:
    try:
        import edge_tts

        candidates = [
            VOICE,
            "en-US-AndrewNeural",
            "en-US-BrianMultilingualNeural",
            "en-US-AvaMultilingualNeural",
        ]
        for voice in candidates:
            try:
                communicate = edge_tts.Communicate(NARRATION, voice=voice, rate=VOICE_RATE)
                await communicate.save(str(path))
                if path.exists() and path.stat().st_size > 1000:
                    print(f"voice: {voice} rate={VOICE_RATE}")
                    return True
            except Exception:
                continue
        return False
    except Exception as exc:
        print(f"voice skip: {exc}")
        return False


def run_ffmpeg(args: list[str]) -> None:
    cmd = [str(FFMPEG), "-y", *args]
    print("ffmpeg:", " ".join(cmd[:10]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:] if r.stderr else r.stdout)
        raise RuntimeError("ffmpeg failed")


def main() -> int:
    if not FFMPEG.exists():
        print("ffmpeg missing", FFMPEG)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    print("Rendering commercial scenes...")
    render_frames()
    total_sec = sum(s[1] for s in SCENES)

    silent = OUT / "demo_silent.mp4"
    run_ffmpeg(
        [
            "-framerate",
            str(FPS),
            "-i",
            str(FRAMES / "f_%05d.png"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            str(silent),
        ]
    )

    music = OUT / "bed.wav"
    make_music(music, total_sec + 2.0)

    voice = OUT / "narration.mp3"
    has_voice = asyncio.run(make_voice(voice))

    final = OUT / "eliora-media-vault-demo.mp4"
    if has_voice:
        # mix: voice loud, music soft bed
        run_ffmpeg(
            [
                "-i",
                str(silent),
                "-i",
                str(voice),
                "-i",
                str(music),
                "-filter_complex",
                "[0:v]tpad=stop_mode=clone:stop_duration=8[v];"
                "[1:a]volume=1.0[va];"
                "[2:a]volume=0.14[ma];"
                "[va][ma]amix=inputs=2:duration=first:dropout_transition=2[a]",
                "-map",
                "[v]",
                "-map",
                "[a]",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-shortest",
                str(final),
            ]
        )
    else:
        run_ffmpeg(
            [
                "-i",
                str(silent),
                "-i",
                str(music),
                "-filter_complex",
                "[1:a]volume=0.25[a]",
                "-map",
                "0:v",
                "-map",
                "[a]",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-shortest",
                str(final),
            ]
        )

    web = ROOT / "web" / "demo.mp4"
    shutil.copy2(final, web)
    print("WROTE", final, final.stat().st_size)
    print("COPIED", web)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
