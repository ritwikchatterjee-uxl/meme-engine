"""Pull per-post insights for everything in posts/posted and write data/insights.csv
(a full snapshot, overwritten on each run) plus data/account.csv (one row appended per day).
The weekly agent reads these files; no Claude tokens are spent here.
"""
import csv, json, os
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
API = f"{CFG['graph_host']}/{CFG['graph_version']}"
IG_ID = (os.environ.get("IG_USER_ID") or CFG["ig_user_id"]).strip().lstrip("﻿").strip()
TOKEN = os.environ["IG_ACCESS_TOKEN"].strip().lstrip("﻿").strip()
METRICS = ["reach", "likes", "comments", "saved", "shares", "views", "total_interactions", "follows", "profile_visits"]


def get(path, **params):
    params["access_token"] = TOKEN
    r = requests.get(f"{API}/{path}", params=params, timeout=60)
    return r.json() if r.ok else {"error": r.status_code, "body": r.text[:300]}


def media_metrics(mid, is_album):
    out = {}
    # albums (carousels) can reject some metrics; ask one at a time so a bad metric doesn't sink the rest
    for m in METRICS:
        res = get(f"{mid}/insights", metric=m)
        try:
            out[m] = res["data"][0]["values"][0]["value"]
        except Exception:
            out[m] = ""
    basic = get(mid, fields="like_count,comments_count,permalink")
    out["like_count"] = basic.get("like_count", "")
    out["comments_count"] = basic.get("comments_count", "")
    out["permalink"] = basic.get("permalink", "")
    return out


def main():
    rows = []
    for p in sorted((ROOT / "posts" / "posted").glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        if not s.get("media_id"):
            continue
        posted = datetime.fromisoformat(s["posted_utc"]) if s.get("posted_utc") else None
        if posted and (datetime.now(timezone.utc) - posted).days > 45:
            continue  # metrics have settled; keep the daily call count bounded
        m = media_metrics(s["media_id"], len(s["slides"]) > 1)
        rows.append({"id": s["id"], "posted_utc": s.get("posted_utc", ""), "slides": len(s["slides"]),
                     **{f"tag_{k}": v for k, v in s.get("tags", {}).items()}, **m})
    (ROOT / "data").mkdir(exist_ok=True)
    if rows:
        keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("id", "posted_utc"), k))
        # merge with previous snapshot so posts older than 45 days keep their final numbers
        old = ROOT / "data" / "insights.csv"
        if old.exists():
            seen = {r["id"] for r in rows}
            with open(old, encoding="utf-8") as f:
                rows += [r for r in csv.DictReader(f) if r["id"] not in seen]
        keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("id", "posted_utc"), k))
        with open(ROOT / "data" / "insights.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
    me = get(IG_ID, fields="followers_count,media_count,username")
    acc = ROOT / "data" / "account.csv"
    new = not acc.exists()
    with open(acc, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date_utc", "followers", "media_count"])
        w.writerow([datetime.now(timezone.utc).date().isoformat(), me.get("followers_count", ""), me.get("media_count", "")])
    print(f"insights: {len(rows)} posts; followers={me.get('followers_count')}")


if __name__ == "__main__":
    main()
