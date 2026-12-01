"""Turn the README's audio samples into short videos GitHub can play inline.

Origin: copied from the Episode II kit (docs/gallery/make_audio_videos.py);
the samples, cards and background renders are this kit's own.

GitHub strips <audio> from a README, but plays a video uploaded as an
attachment. Each video is a still card (a map render from this folder's
gallery, darkened, with the track's title) under a moving waveform of the
sample's own audio; the audio is the sample unchanged (re-encoded to AAC).

    python docs/gallery/make_audio_videos.py --out av/

Needs ffmpeg and Pillow (Pillow only for this script; the kit does not use it).
"""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

DOCS = Path(__file__).resolve().parents[1]
SAMPLES = DOCS / "samples"
GALLERY = DOCS / "images" / "gallery"
W, H = 960, 400
FONT_DIRS = [Path("/System/Library/Fonts/Supplemental"), Path("C:/Windows/Fonts"),
             Path("/usr/share/fonts/truetype/dejavu")]

MUSIC = [  # sample, title, subtitle, background render
    ("bgm_m01.mp3", "M01", "snd/adx/M01.adx", "E3_CIT01"),
    ("bgm_m11.mp3", "M11", "snd/adx/M11.adx", "E3_ELS05"),
    ("bgm_m56.mp3", "M56", "snd/adx/M56.adx", "E3_KYO06"),
    ("bgm_m78.mp3", "M78", "snd/adx/M78.adx", "E3_SYU01"),
    ("bgm_a01.mp3", "A01", "snd/adx/A01.adx", "E3_HOS01"),
]
SHORT = [  # played one after another in one video, each with its own card
    ("voice_s030100_do_it_anytime.mp3", "\u201cDo it anytime, KOS-MOS!\u201d", "movie s030100, with \u201cAcknowledged.\u201d"),
    ("voice_s031300_i_am_order.mp3", "\u201cI am order!\u201d", "movie s031300, with \u201cNot you, KOS-MOS!\u201d"),
    ("voice_s083110_fear_drives_evolution.mp3", "\u201cFear drives evolution.\u201d", "movie s083110 (Disc 2)"),
    ("voice_s093500_zarathustra_shall_speak.mp3", "\u201cZarathustra shall speak!\u201d", "movie s093500 (Disc 2), after \u201cWhen Mary fulfills her duty,\u201d"),
    ("voice_s094820_i_am_not_mary.mp3", "\u201cI am not Mary.\u201d", "movie s094820 (Disc 2), with \u201cI am... KOS-MOS!\u201d"),
    ("voice_bat_voice_allen_bst1.mp3", "A battle callout", "snd/adx/bat_voice/allen_bst1.adx"),
    ("voice_sys_system01.mp3", "A system jingle", "snd/adx/sys/system01.adx"),
    ("sfx_CIT_c03.mp3", "A field sound effect", "snd/dat/CIT.dap, cue 3"),
]


def font(names, size):
    for d in FONT_DIRS:
        for n in names:
            if (d / n).exists():
                return ImageFont.truetype(str(d / n), size)
    return ImageFont.load_default()


def card(title: str, sub: str, render: str | None, note: str) -> Image.Image:
    if render:
        bg = Image.open(GALLERY / f"{render}.jpg").convert("RGB")
        scale = max(W / bg.width, H / bg.height)
        bg = bg.resize((round(bg.width * scale), round(bg.height * scale)), Image.LANCZOS)
        left, top = (bg.width - W) // 2, (bg.height - H) // 2
        bg = bg.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(2))
    else:
        bg = Image.new("RGB", (W, H), (8, 14, 28))
    shade = Image.new("L", (W, H))
    ImageDraw.Draw(shade).rectangle((0, 0, W, H), fill=150)
    img = Image.composite(Image.new("RGB", (W, H), (4, 8, 18)), bg, shade)
    d = ImageDraw.Draw(img)
    d.text((40, 34), "XENOSAGA EPISODE III", font=font(["Georgia.ttf", "georgia.ttf", "DejaVuSerif.ttf"], 20),
           fill=(120, 190, 230))
    d.text((40, 66), title, font=font(["Georgia Bold.ttf", "georgiab.ttf", "DejaVuSerif-Bold.ttf"], 48),
           fill=(240, 240, 245))
    d.text((40, 128), sub, font=font(["Arial Unicode.ttf", "arial.ttf", "DejaVuSans.ttf"], 20), fill=(200, 205, 215))
    d.text((40, H - 34), note, font=font(["Arial Unicode.ttf", "arial.ttf", "DejaVuSans.ttf"], 14),
           fill=(150, 160, 175))
    return img


def video(png: Path, audio: Path, out: Path, pad: float = 0.0) -> None:
    af = f"apad=pad_dur={pad}" if pad else "anull"
    graph = (f"[1:a]{af},asplit[a][w];"
             f"[w]showwaves=s={W}x150:mode=cline:rate=25:scale=sqrt:colors=0x7fd4ff[wave];"
             f"[0:v][wave]overlay=0:{H - 200}:shortest=1,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(png),
                    "-i", str(audio), "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-tune", "stillimage",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)],
                   check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    note = "The game's own recording, decoded by the kit from its ADX stream \u00b7 background: the kit's render of map {}"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for mp3, title, sub, render in MUSIC:
            png = td / f"{mp3}.png"
            card(title, sub, render, note.format(render)).save(png)
            video(png, SAMPLES / mp3, out / mp3.replace(".mp3", ".mp4"))
        parts = []
        for i, (mp3, title, sub) in enumerate(SHORT):
            png = td / f"s{i}.png"
            card(title, sub, None, "Decoded by the kit from the retail discs").save(png)
            part = td / f"s{i}.mp4"
            video(png, SAMPLES / mp3, part, pad=1.2)
            parts.append(part)
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-c", "copy", "-movflags", "+faststart", str(out / "voices_and_effects.mp4")], check=True)
    for f in sorted(out.glob("*.mp4")):
        print(f"{f.stat().st_size // 1024:6d} KB  {f.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
