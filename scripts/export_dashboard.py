"""Export dashboard CSVs (calendar, per-post performance, account growth) into dashboard/."""
import csv, json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dashboard"
OUT.mkdir(exist_ok=True)
IST = timezone(timedelta(hours=5, minutes=30))


def ist(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(IST)


perf = {}
ins = ROOT / "data" / "insights.csv"
if ins.exists():
    with open(ins, encoding="utf-8") as f:
        perf = {r["id"]: r for r in csv.DictReader(f)}

rows = []
for status, folder in (("Posted", "posted"), ("Scheduled", "queue"), ("Failed", "failed")):
    for p in sorted((ROOT / "posts" / folder).glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        when = ist(s.get("posted_utc") or s["scheduled_utc"])
        first = s["slides"][0]
        hook = first.get("title") or first.get("text") or first.get("top") or ""
        hook = " ".join(hook.split())
        rows.append({
            "post_id": s["id"], "status": status,
            "date": when.strftime("%Y-%m-%d"), "time_ist": when.strftime("%H:%M"),
            "pillar": s["tags"].get("pillar", ""), "format": s["tags"].get("format", ""),
            "language": s["tags"].get("lang", ""), "slides": len(s["slides"]),
            "hook": hook[:90] + ("…" if len(hook) > 90 else ""),
            "link": perf.get(s["id"], {}).get("permalink", ""),
        })
rows.sort(key=lambda r: (r["date"], r["time_ist"]))
with open(OUT / "calendar.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

cols = ["post_id", "posted_ist", "pillar", "format", "slides", "reach", "views", "likes", "comments", "saved", "shares", "follows", "profile_visits"]
prow = []
for pid, r in perf.items():
    def n(k):
        v = r.get(k) or r.get({"likes": "like_count", "comments": "comments_count"}.get(k, ""), "")
        return v if v not in (None, "") else ""
    prow.append({"post_id": pid, "posted_ist": ist(r["posted_utc"]).strftime("%Y-%m-%d %H:%M") if r.get("posted_utc") else "",
                 "pillar": r.get("tag_pillar", ""), "format": r.get("tag_format", ""), "slides": r.get("slides", ""),
                 **{k: n(k) for k in cols[5:]}})
with open(OUT / "performance.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(prow)

acc = ROOT / "data" / "account.csv"
arow = []
if acc.exists():
    with open(acc, encoding="utf-8") as f:
        last = {}
        for r in csv.DictReader(f):
            last[r["date_utc"]] = r  # one row per day, latest wins
        arow = [{"date": d, "followers": r["followers"], "posts": r["media_count"]} for d, r in sorted(last.items())]
with open(OUT / "growth.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["date", "followers", "posts"]); w.writeheader(); w.writerows(arow)
print(len(rows), "calendar rows;", len(prow), "performance rows;", len(arow), "growth rows")
