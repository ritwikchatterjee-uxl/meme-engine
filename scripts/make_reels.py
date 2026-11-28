"""Create reel specs that re-cut existing (approved) feed posts as Reels.

Usage: python scripts/make_reels.py 2026-11-29=2026-12-01-a 2026-11-30=2026-12-03-b ...
         [--hook 2026-11-29="POV: ..."]
Each pair writes posts/queue/<date>-r.json scheduled at REEL_SLOT_UTC (14:30 IST, published ~15:00).
The source must already be published (or publish before the reel's date): a Reel of yesterday's best meme
reaches non-followers, while the feed post served followers.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REEL_SLOT_UTC = "09:00:00Z"


def find(src_id):
    for folder in ("posted", "queue"):
        for p in (ROOT / "posts" / folder).glob("*.json"):
            s = json.loads(p.read_text(encoding="utf-8"))
            if s["id"] == src_id:
                return s
    sys.exit(f"source {src_id} not found")


def main():
    args, hooks = sys.argv[1:], {}
    pairs = []
    i = 0
    while i < len(args):
        if args[i] == "--hook":
            d, h = args[i + 1].split("=", 1)
            hooks[d] = h
            i += 2
            continue
        pairs.append(args[i].split("=", 1))
        i += 1
    for date, src_id in pairs:
        s = find(src_id)
        spec = {
            "id": f"{date}-r",
            "kind": "reel",
            "source_id": src_id,
            "scheduled_utc": f"{date}T{REEL_SLOT_UTC}",
            "slides": s["slides"],
            "caption": s["caption"],
            "hashtags": s["hashtags"],
            "tags": {**s["tags"], "format": "reel"},
        }
        if s.get("template"):
            spec["template"] = s["template"]
        if hooks.get(date):
            spec["reel_hook"] = hooks[date]
        out = ROOT / "posts" / "queue" / f"{date}-r.json"
        out.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("wrote", out.name, "<-", src_id)


if __name__ == "__main__":
    main()
