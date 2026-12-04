"""Exit-cheap check for the dispatch path: is anything in the queue due (or overdue)?
Stdlib only, so the workflow can skip setup-python and pip when the answer is no.
Writes due=true/false to $GITHUB_OUTPUT."""
import json, os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
now = datetime.now(timezone.utc)
due = any(datetime.fromisoformat(json.loads(p.read_text(encoding="utf-8"))["scheduled_utc"].replace("Z", "+00:00")) <= now
          for p in (ROOT / "posts" / "queue").glob("*.json"))
print("due" if due else "nothing due")
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"due={'true' if due else 'false'}\n")
