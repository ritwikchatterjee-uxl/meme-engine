"""Fail (red workflow + GitHub email) if a slot was missed in the last day, or a post landed in posts/failed/.

A missed post is moved to a 10:30 IST catch-up slot by the publisher and keeps its original slot in
missed_utc, with moved_utc stamped on every move. A post still sitting in the queue more than STALE_HOURS late means the publisher hasn't
run at all, i.e. the cron-job.org trigger (SETUP.md) has stopped.
"""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STALE_HOURS = 4  # keep equal to publish.py (not imported: the health check doesn't install Pillow)


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


now = datetime.now(timezone.utc)
bad = []
for p in sorted((ROOT / "posts" / "queue").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    if ts(d["scheduled_utc"]) < now - timedelta(hours=STALE_HOURS):
        bad.append(f"publisher not running: {d['id']} still queued for {d['scheduled_utc']}")
for folder in ("queue", "posted"):
    for p in sorted((ROOT / "posts" / folder).glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("moved_utc") and ts(d["moved_utc"]) > now - timedelta(hours=24):
            bad.append(f"missed slot: {d['id']} ({d['missed_utc']}), moved to {d['scheduled_utc']}")
for p in sorted((ROOT / "posts" / "failed").glob("*.json")):
    bad.append(f"failed post: {p.stem}")
if bad:
    sys.exit("SLOT CHECK FAILED\n" + "\n".join(bad))
print("ok: no missed slots in the last 24h")
