"""Weekly health check: the system-user token never expires but can be revoked.
Fails loudly (red workflow + GitHub email) if the API can't reach the account."""
import json, os, sys
from pathlib import Path
import requests

CFG = json.loads((Path(__file__).resolve().parent.parent / "config.json").read_text(encoding="utf-8"))
ig = (os.environ.get("IG_USER_ID") or CFG["ig_user_id"]).strip().lstrip("﻿").strip()
r = requests.get(f"{CFG['graph_host']}/{CFG['graph_version']}/{ig}",
                 params={"fields": "username,followers_count", "access_token": os.environ["IG_ACCESS_TOKEN"].strip().lstrip("﻿").strip()}, timeout=60)
if not r.ok:
    sys.exit(f"HEALTH CHECK FAILED {r.status_code}: {r.text[:300]}")
d = r.json()
print(f"ok: @{d['username']} followers={d.get('followers_count')}")
