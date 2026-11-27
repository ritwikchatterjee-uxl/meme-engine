"""Refresh the 60-day Instagram long-lived token and write it back to the GitHub Actions secret.
Env: IG_ACCESS_TOKEN, GH_PAT (fine-grained PAT with 'Secrets: read & write' on this repo), GITHUB_REPOSITORY.
Runs weekly; the token must be at least 24h old, which is always true here.
"""
import os, subprocess, sys
import requests

r = requests.get("https://graph.instagram.com/refresh_access_token",
                 params={"grant_type": "ig_refresh_token", "access_token": os.environ["IG_ACCESS_TOKEN"]}, timeout=60)
if not r.ok:
    sys.exit(f"refresh failed: {r.status_code} {r.text[:300]}")
new = r.json()["access_token"]
days = r.json().get("expires_in", 0) // 86400
env = dict(os.environ, GH_TOKEN=os.environ["GH_PAT"])
subprocess.run(["gh", "secret", "set", "IG_ACCESS_TOKEN", "--repo", os.environ["GITHUB_REPOSITORY"], "--body", new],
               check=True, env=env)
print(f"token refreshed; valid ~{days} days")
