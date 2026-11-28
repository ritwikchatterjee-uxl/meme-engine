"""Turn a post spec's rendered 4:5 slides into a 9:16 Reel (MP4, H.264 + silent AAC, 30 fps).

Reels are the format Instagram shows to non-followers, so the pipeline re-cuts approved memes as Reels.
A reel spec is a normal spec plus:
  "kind": "reel"
  "reel_hook": "optional short line shown above the meme"  (lint checks it like any other text)
  "source_id": "id of the feed post it repurposes" (bookkeeping only)
With a reel_hook, a carousel's cover slide is dropped. Each slide is shown SINGLE_SECS (1 slide) or MULTI_SECS (carousels). Needs ffmpeg on PATH
(GitHub's ubuntu runners have it) or the imageio-ffmpeg package.

Usage: python scripts/reel.py --id X     # build posts/videos/<id>.mp4 from the queue spec (for previews)
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import CFG, T, W, H, font, fit_text, draw_lines, image_name, render_post  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RW, RH = 1080, 1920
SINGLE_SECS = 7
MULTI_SECS = 4


def ffmpeg_bin():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg not found (install ffmpeg or pip install imageio-ffmpeg)")


def frame(spec, n):
    canvas = Image.new("RGB", (RW, RH), T["bg"])
    d = ImageDraw.Draw(canvas)
    top = (RH - H) // 2 - 60  # sit a little high: Instagram's caption overlay covers the bottom
    hook = spec.get("reel_hook", "").strip()
    if hook:
        f, lines, size = fit_text(d, hook, "display", RW - 120, top - 80, start=72, minimum=40, spacing=1.2)
        block = len(lines) * size * 1.2
        draw_lines(d, lines, f, size, 60, (top - block) / 2 + 10, T["text"], spacing=1.2, center_w=RW - 120)
    canvas.paste(Image.open(ROOT / "posts" / "images" / image_name(spec, n)), ((RW - W) // 2, top))
    f = font("sans", 34, 700)
    cta = "follow @" + CFG["handle"] + " for daily suffering"
    d.text(((RW - d.textlength(cta, font=f)) / 2, top + H + 40), cta, font=f, fill=T["accent"])
    return canvas


def build_reel(spec, out_dir=None):
    """Render any missing slide images, then write the MP4 and return its path."""
    render_post(spec)
    out_dir = Path(out_dir or ROOT / "posts" / "videos")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{spec['id']}.mp4"
    n = len(spec["slides"])
    # a carousel's cover slide says "swipe ->"; when the reel has its own hook, the hook replaces the cover
    first = 2 if n > 1 and spec.get("reel_hook") else 1
    secs = SINGLE_SECS if n == 1 else MULTI_SECS
    count = n - first + 1
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        lines = []
        for i in range(first, n + 1):
            p = tmp / f"f{i}.png"
            frame(spec, i).save(p)
            lines += [f"file '{p.as_posix()}'", f"duration {secs}"]
        lines.append(f"file '{(tmp / f'f{n}.png').as_posix()}'")  # concat demuxer drops the last duration otherwise
        (tmp / "list.txt").write_text("\n".join(lines), encoding="utf-8")
        cmd = [ffmpeg_bin(), "-y", "-loglevel", "error",
               "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
               "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
               "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-crf", "20",
               "-g", "60", "-c:a", "aac", "-b:a", "128k", "-t", str(secs * count),
               "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    return out


def main():
    args = sys.argv[1:]
    if "--id" not in args:
        sys.exit(__doc__)
    want = args[args.index("--id") + 1]
    for folder in ("queue", "posted"):
        for p in (ROOT / "posts" / folder).glob("*.json"):
            spec = json.loads(p.read_text(encoding="utf-8"))
            if spec["id"] == want:
                print("built", build_reel(spec))
                return
    sys.exit(f"no spec with id {want}")


if __name__ == "__main__":
    main()
