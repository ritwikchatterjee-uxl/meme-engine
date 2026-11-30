"""Fail (red workflow + GitHub email) if any queued post missed its slot or landed in posts/failed/."""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STALE_HOURS = 4  # keep equal to publish.py (not imported: the health check doesn't install Pillow)

cut = datetime.now(timezone.utc) - timedelta(hours=STALE_HOURS)
bad = []
for p in sorted((ROOT / "posts" / "queue").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    if datetime.fromisoformat(d["scheduled_utc"].replace("Z", "+00:00")) < cut:
        bad.append(f"missed slot: {d['id']} ({d['scheduled_utc']})")
for p in sorted((ROOT / "posts" / "failed").glob("*.json")):
    bad.append(f"failed post: {p.stem}")
if bad:
    sys.exit("SLOT CHECK FAILED\n" + "\n".join(bad))
print("ok: no missed slots")
