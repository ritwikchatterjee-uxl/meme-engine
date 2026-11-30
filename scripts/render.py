"""Render post specs (posts/queue/*.json) into 1080x1350 JPEGs (posts/images/<id>-<n>.jpg).

Templates (each slide has a "template" key, or inherits the post's):
  tweet     {"text": "..."}                                   page-voice text post
  versus    {"top_label","top","bottom_label","bottom"}        two-panel contrast
  chart     {"title","points":[..numbers..],"notes":[{"i":idx,"text":".."}],"up":bool}
  terminal  {"title","rows":[{"name":"..","value":"..","chg":-4.2}],"footer":".."}
  meme      {"text","image":"posts/assets/x.jpg"}             our joke above an owner-supplied image
  quote     {"text","source"}                                  big statement / textbook-style

Usage: python scripts/render.py            # render specs missing images
       python scripts/render.py --all      # re-render everything in the queue
       python scripts/render.py --id X     # one post
"""
import json, sys, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
T = CFG["theme"]
W, H = 1080, 1350
FONTS = ROOT / "fonts"


def font(kind, size, weight=None):
    if kind == "display":
        return ImageFont.truetype(str(FONTS / "Anton-Regular.ttf"), size)
    path = FONTS / ("JetBrainsMono.ttf" if kind == "mono" else "Inter.ttf")
    f = ImageFont.truetype(str(path), size)
    try:
        axes = f.get_variation_axes()
        vals = []
        for a in axes:
            name = a.get("name", b"")
            name = name.decode() if isinstance(name, bytes) else str(name)
            if "eight" in name:
                vals.append(weight or 400)
            else:
                vals.append(a.get("default", a["minimum"]))
        f.set_variation_by_axes(vals)
    except Exception:
        pass
    return f


def wrap(draw, text, fnt, max_w):
    """Wrap text to pixel width, respecting explicit newlines."""
    out = []
    for para in text.split("\n"):
        words, line = para.split(" "), ""
        for w in words:
            trial = (line + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                line = trial
            else:
                if line:
                    out.append(line)
                line = w
        out.append(line)
    return out


def fit_text(draw, text, kind, max_w, max_h, start=84, minimum=36, weight=None, spacing=1.25):
    size = start
    while size >= minimum:
        f = font(kind, size, weight)
        lines = wrap(draw, text, f, max_w)
        if len(lines) * size * spacing <= max_h:
            return f, lines, size
        size -= 4
    f = font(kind, minimum, weight)
    return f, wrap(draw, text, f, max_w), minimum


def draw_lines(draw, lines, f, size, x, y, fill, spacing=1.25, center_w=None):
    for ln in lines:
        if center_w:
            lx = x + (center_w - draw.textlength(ln, font=f)) / 2
        else:
            lx = x
        draw.text((lx, y), ln, font=f, fill=fill)
        y += size * spacing
    return y


def footer(draw, light=False):
    f = font("sans", 30, 600)
    txt = "@" + CFG["handle"]
    col = T["muted"]
    draw.text((W - 60 - draw.textlength(txt, font=f), H - 80), txt, font=f, fill=col)


def base(bg=None):
    img = Image.new("RGB", (W, H), bg or T["bg"])
    return img, ImageDraw.Draw(img)


def t_tweet(s):
    img, d = base()
    # header: avatar circle + name + handle
    d.ellipse((80, 200, 190, 310), fill=T["accent"])
    ini = CFG["brand_name"][:1].upper()
    fi = font("display", 64)
    d.text((135 - d.textlength(ini, font=fi) / 2, 212), ini, font=fi, fill=T["bg"])
    d.text((215, 210), CFG["brand_name"], font=font("sans", 44, 700), fill=T["text"])
    d.text((215, 265), "@" + CFG["handle"], font=font("sans", 34, 400), fill=T["muted"])
    f, lines, size = fit_text(d, s["text"], "sans", W - 160, 720, start=72, weight=500)
    draw_lines(d, lines, f, size, 80, 380, T["text"])
    d.line((80, 1150, W - 80, 1150), fill="#263043", width=2)
    d.text((80, 1175), s.get("meta", "Posted from the trading floor (my hostel bed)"),
           font=font("sans", 28, 400), fill=T["muted"])
    return img


def t_versus(s):
    img, d = base()
    half = (H - 40) // 2
    for i, (lab, body, col) in enumerate([
        (s.get("top_label", "EXPECTATION"), s["top"], T["green"]),
        (s.get("bottom_label", "REALITY"), s["bottom"], T["red"]),
    ]):
        y0 = 40 + i * half
        d.rectangle((40, y0, W - 40, y0 + half - 30), fill=T["panel"])
        d.rectangle((40, y0, 56, y0 + half - 30), fill=col)
        d.text((90, y0 + 40), lab.upper(), font=font("display", 56), fill=col)
        f, lines, size = fit_text(d, body, "sans", W - 200, half - 200, start=64, weight=600)
        draw_lines(d, lines, f, size, 90, y0 + 140, T["text"])
    footer(d)
    return img


def t_chart(s):
    img, d = base()
    f, lines, size = fit_text(d, s["title"], "display", W - 160, 260, start=86, minimum=48, spacing=1.1)
    draw_lines(d, lines, f, size, 80, 90, T["text"], spacing=1.1)
    pts = s["points"]
    x0, x1, y0, y1 = 100, W - 80, 430, 1150
    lo, hi = min(pts), max(pts)
    rng = (hi - lo) or 1
    for gy in range(5):
        yy = y0 + gy * (y1 - y0) / 4
        d.line((x0, yy, x1, yy), fill="#1E2736", width=2)
    coords = [(x0 + i * (x1 - x0) / (len(pts) - 1), y1 - (p - lo) / rng * (y1 - y0)) for i, p in enumerate(pts)]
    up = s.get("up", pts[-1] >= pts[0])
    col = T["green"] if up else T["red"]
    poly = coords + [(x1, y1), (x0, y1)]
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shade).polygon(poly, fill=Image.new("RGB", (1, 1), col).getpixel((0, 0)) + (40,))
    img.paste(shade, (0, 0), shade)
    d = ImageDraw.Draw(img)
    d.line(coords, fill=col, width=7, joint="curve")
    fn = font("sans", 32, 700)
    for n in s.get("notes", []):
        cx, cy = coords[n["i"]]
        d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=T["accent"])
        nl = wrap(d, n["text"], fn, 330)
        tw = max(d.textlength(l, font=fn) for l in nl)
        bx = min(max(cx - tw / 2, 50), W - 50 - tw)
        by = cy - 40 - len(nl) * 40 if cy > y0 + 200 else cy + 30
        d.rounded_rectangle((bx - 16, by - 10, bx + tw + 16, by + len(nl) * 40 + 6), 12, fill=T["panel"])
        draw_lines(d, nl, fn, 32, bx, by, T["accent"])
    if s.get("xlabel"):
        d.text((x0, y1 + 20), s["xlabel"], font=font("sans", 28, 400), fill=T["muted"])
    footer(d)
    return img


def t_terminal(s):
    img, d = base("#000000")
    d.rectangle((0, 0, W, 110), fill=T["accent"])
    d.text((50, 22), s.get("title", "MARKET WATCH").upper(), font=font("mono", 56, 800), fill="#000000")
    fm, fb = font("mono", 40, 500), font("mono", 40, 800)
    y = 180
    d.text((50, y), "TICKER", font=fm, fill=T["muted"])
    d.text((W - 50 - d.textlength("CHG", font=fm), y), "CHG", font=fm, fill=T["muted"])
    y += 80
    for r in s["rows"]:
        chg = r.get("chg", 0)
        col = T["green"] if chg >= 0 else T["red"]
        name_lines = wrap(d, r["name"].upper(), fb, 620)
        draw_lines(d, name_lines, fb, 40, 50, y, T["text"], spacing=1.2)
        if r.get("value"):
            d.text((50, y + len(name_lines) * 48), r["value"], font=fm, fill=T["muted"])
        tri = "+" if chg >= 0 else ""
        txt = f"{tri}{chg:.1f}%"
        d.text((W - 50 - d.textlength(txt, font=fb), y), txt, font=fb, fill=col)
        y += len(name_lines) * 48 + (60 if r.get("value") else 20) + 30
        d.line((50, y - 15, W - 50, y - 15), fill="#1A1A1A", width=2)
    if s.get("footer"):
        f, lines, size = fit_text(d, s["footer"], "mono", W - 100, 200, start=36, minimum=26)
        draw_lines(d, lines, f, size, 50, H - 110 - len(lines) * size * 1.25, T["accent"])
    footer(d)
    return img


def t_quote(s):
    img, d = base(T["accent"])
    f, lines, size = fit_text(d, s["text"], "display", W - 160, 900, start=120, minimum=56, spacing=1.08)
    total = len(lines) * size * 1.08
    y = (H - total) / 2 - 40
    draw_lines(d, lines, f, size, 80, y, T["bg"], spacing=1.08)
    if s.get("source"):
        d.text((80, y + total + 40), "- " + s["source"], font=font("sans", 36, 600), fill=T["bg"])
    ft = font("sans", 30, 700)
    txt = "@" + CFG["handle"]
    d.text((W - 60 - d.textlength(txt, font=ft), H - 80), txt, font=ft, fill=T["bg"])
    return img


def t_meme(s):
    img, d = base()
    f, lines, size = fit_text(d, s["text"], "sans", W - 120, 300, start=64, weight=700)
    y = 60
    draw_lines(d, lines, f, size, 60, y, T["text"])
    top = int(y + len(lines) * size * 1.25 + 40)
    pic = ImageOps.exif_transpose(Image.open(ROOT / s["image"])).convert("RGB")
    pic = ImageOps.contain(pic, (W - 80, H - top - 120))
    img.paste(pic, ((W - pic.width) // 2, top + (H - top - 120 - pic.height) // 2))
    footer(d)
    return img


TEMPLATES = {"meme": t_meme, "tweet": t_tweet, "versus": t_versus, "chart": t_chart, "terminal": t_terminal, "quote": t_quote}


def image_name(spec, n):
    """Content-addressed filename: changes whenever the slide text, handle, brand, theme or renderer changes,
    so edited posts always re-render and the raw.githubusercontent CDN never serves a stale copy."""
    slide = dict(spec["slides"][n - 1])
    slide.setdefault("template", spec.get("template"))
    key = json.dumps([slide, CFG["handle"], CFG["brand_name"], T, RENDER_VERSION], sort_keys=True, ensure_ascii=False)
    return f"{spec['id']}-{n}-{hashlib.sha1(key.encode()).hexdigest()[:8]}.jpg"


RENDER_VERSION = 1  # bump when template code changes to force re-render


def render_post(spec, force=False):
    paths = []
    (ROOT / "posts" / "images").mkdir(parents=True, exist_ok=True)
    for n, slide in enumerate(spec["slides"], 1):
        out = ROOT / "posts" / "images" / image_name(spec, n)
        if out.exists() and not force:
            continue
        tpl = slide.get("template", spec.get("template"))
        TEMPLATES[tpl](slide).save(out, "JPEG", quality=92, optimize=True)
        paths.append(out)
    return paths


def main():
    args = sys.argv[1:]
    for p in sorted((ROOT / "posts" / "queue").glob("*.json")):
        spec = json.loads(p.read_text(encoding="utf-8"))
        if "--id" in args and spec["id"] != args[args.index("--id") + 1]:
            continue
        out = render_post(spec, force="--all" in args or "--id" in args)
        if out:
            print("rendered", spec["id"], len(out), "slide(s)")


if __name__ == "__main__":
    main()
