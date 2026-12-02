"""Publish due posts from posts/queue to Instagram via the official Content Publishing API.

Env: IG_ACCESS_TOKEN (never-expiring system-user token), IG_USER_ID (falls back to config.json).
A post is due when scheduled_utc <= now. At most MAX_PER_RUN posts per run (protects against backlog floods).
On success, the spec moves to posts/posted/ with media_id and posted_utc added.
Image URLs are served from the public GitHub repo (raw.githubusercontent.com).
Specs with "kind": "reel" are built into an MP4 (scripts/reel.py) and sent by resumable upload.
Optional "collaborators": ["handle", ...] (max 3) sends a collab invite on any post type.

Usage: python scripts/publish.py            # publish due posts
       python scripts/publish.py --id X     # publish one post now (test)
       python scripts/publish.py --dry-run
       python scripts/publish.py --id X --no-publish   # build + upload + wait for FINISHED, but don't publish
"""
import json, os, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import image_name  # noqa: E402  (same content-hashed filenames as the renderer)
from lint import check as lint_check  # noqa: E402
from reel import build_reel  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
API = f"{CFG['graph_host']}/{CFG['graph_version']}"
MAX_PER_RUN = 1
MIN_GAP_HOURS = 1.0    # slots are >= 2h apart; 1h stops a backlog flood without pushing a late post's neighbour back
STALE_HOURS = 4        # posts this late are moved to the next free catch-up slot (see reschedule_stale)
CATCHUP_UTC = (5, 0)   # 10:30 IST: kept free by the weekly plan, used only for missed posts
MAX_ATTEMPTS = 3       # after this many failures a post moves to posts/failed/


def _env(name, default=None):
    v = os.environ.get(name)
    return v.strip().lstrip("﻿").strip() if v else default


def token():
    t = _env("IG_ACCESS_TOKEN")
    if not t:
        sys.exit("IG_ACCESS_TOKEN not set")
    return t


def call(method, path, **params):
    params["access_token"] = token()
    r = requests.request(method, f"{API}/{path}", params=params if method == "GET" else None,
                         data=params if method == "POST" else None, timeout=60)
    if r.status_code >= 400:
        # never echo the token
        raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:500]}")
    return r.json()


def ig_user_id():
    # system-user token: /me is the system user, so the IG account id must be explicit
    return _env("IG_USER_ID") or CFG["ig_user_id"]


def image_url(spec, n):
    return f"https://raw.githubusercontent.com/{CFG['repo']}/{CFG['branch']}/posts/images/{image_name(spec, n)}"


def last_posted():
    times = []
    for p in (ROOT / "posts" / "posted").glob("*.json"):
        t = json.loads(p.read_text(encoding="utf-8")).get("posted_utc")
        if t:
            times.append(datetime.fromisoformat(t))
    return max(times) if times else None


def wait_ready(container_id, tries=10):
    for _ in range(tries):
        st = call("GET", container_id, fields="status_code")["status_code"]
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {container_id} status {st}")
        time.sleep(15)
    raise RuntimeError(f"container {container_id} not ready in time")


def upload_reel(spec, uid, caption, extra):
    video = build_reel(spec)
    c = call("POST", f"{uid}/media", media_type="REELS", upload_type="resumable", caption=caption, **extra)
    data = video.read_bytes()
    r = requests.post(c["uri"], data=data, timeout=300, headers={
        "Authorization": f"OAuth {token()}", "offset": "0", "file_size": str(len(data))})
    if r.status_code >= 400:
        raise RuntimeError(f"reel upload -> {r.status_code}: {r.text[:500]}")
    wait_ready(c["id"], tries=40)  # video processing takes minutes, not seconds
    return c["id"]


def publish(spec, uid, dry=False):
    caption = spec["caption"].strip() + "\n\n" + " ".join(spec["hashtags"])
    extra = {"collaborators": ",".join(spec["collaborators"][:3])} if spec.get("collaborators") else {}
    if spec.get("kind") == "reel":
        c = upload_reel(spec, uid, caption, extra)
        if dry:
            print("container FINISHED (not published):", c)
            return None
        return call("POST", f"{uid}/media_publish", creation_id=c)["id"]
    n = len(spec["slides"])
    for i in range(1, n + 1):
        if not (ROOT / "posts" / "images" / image_name(spec, i)).exists():
            raise RuntimeError(f"missing image {image_name(spec, i)} (run render.py)")
    if n == 1:
        c = call("POST", f"{uid}/media", image_url=image_url(spec, 1), caption=caption, **extra)["id"]
    else:
        kids = []
        for i in range(1, n + 1):
            kid = call("POST", f"{uid}/media", image_url=image_url(spec, i), is_carousel_item="true")["id"]
            wait_ready(kid)
            kids.append(kid)
        c = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption, **extra)["id"]
    wait_ready(c)
    return call("POST", f"{uid}/media_publish", creation_id=c)["id"]


def reschedule_stale(now, write=True):
    """Move posts more than STALE_HOURS late to the next free 10:30 IST slot instead of dropping them.
    missed_utc keeps the first original slot; moved_utc is stamped on every move (the health check uses it).
    Date-bound posts (pillar "topical", or "dated": true) would say the wrong date later, so they go to
    posts/failed/ instead; the weekly run fixes or drops them."""
    specs = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in sorted((ROOT / "posts" / "queue").glob("*.json"))]
    taken = {s["scheduled_utc"] for _, s in specs}
    moved = []
    for p, spec in sorted(specs, key=lambda x: x[1]["scheduled_utc"]):
        when = datetime.fromisoformat(spec["scheduled_utc"].replace("Z", "+00:00"))
        if (now - when).total_seconds() <= STALE_HOURS * 3600:
            continue
        if spec.get("dated") or spec.get("tags", {}).get("pillar") == "topical":
            spec["missed_utc"] = spec["scheduled_utc"]
            spec["last_error"] = f"missed dated slot {spec['scheduled_utc']}; not moved, the date in it would be wrong"
            print("missed dated post -> failed:", spec["id"], flush=True)
            if write:
                (ROOT / "posts" / "failed").mkdir(exist_ok=True)
                (ROOT / "posts" / "failed" / p.name).write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
                p.unlink()
            moved.append(spec["id"])
            continue
        day = now.replace(hour=CATCHUP_UTC[0], minute=CATCHUP_UTC[1], second=0, microsecond=0)
        while day <= now + timedelta(minutes=10) or day.strftime("%Y-%m-%dT%H:%M:%SZ") in taken:
            day += timedelta(days=1)
        new = day.strftime("%Y-%m-%dT%H:%M:%SZ")
        taken.add(new)
        spec.setdefault("missed_utc", spec["scheduled_utc"])
        spec["scheduled_utc"] = new
        spec["moved_utc"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        print("rescheduled missed", spec["id"], spec["missed_utc"], "->", new, flush=True)
        if write:
            p.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
        moved.append(spec["id"])
    return moved


def main():
    args = sys.argv[1:]
    if "--reel-test" in args:
        # pipeline check: cut any queued/posted spec as a reel, upload, wait for FINISHED, never publish
        want = args[args.index("--reel-test") + 1]
        for p in [*(ROOT / "posts" / "queue").glob("*.json"), *(ROOT / "posts" / "posted").glob("*.json")]:
            spec = json.loads(p.read_text(encoding="utf-8"))
            if spec["id"] == want:
                publish({**spec, "kind": "reel"}, ig_user_id(), dry=True)
                return
        sys.exit(f"no spec {want}")
    forced = args[args.index("--id") + 1] if "--id" in args else None
    now = datetime.now(timezone.utc)
    if not forced:
        reschedule_stale(now, write="--dry-run" not in args)
    queue = []
    for p in sorted((ROOT / "posts" / "queue").glob("*.json")):
        spec = json.loads(p.read_text(encoding="utf-8"))
        when = datetime.fromisoformat(spec["scheduled_utc"].replace("Z", "+00:00"))
        if forced:
            if spec["id"] == forced:
                queue.append((p, spec))
        elif when <= now:
            if (now - when).total_seconds() > STALE_HOURS * 3600:
                continue  # only in --dry-run, where reschedule_stale doesn't write
            queue.append((p, spec))
    queue.sort(key=lambda x: x[1]["scheduled_utc"])
    if not queue:
        print("nothing due")
        return
    last = last_posted()
    if not forced and last and (now - last).total_seconds() < MIN_GAP_HOURS * 3600:
        print(f"last post at {last.isoformat()}; waiting for {MIN_GAP_HOURS}h gap")
        return
    if "--dry-run" in args:
        for _, s in queue:
            print("would publish", s["id"])
        return
    uid = ig_user_id()
    failures = 0
    for p, spec in queue[:MAX_PER_RUN]:
        errs = lint_check(spec)
        try:
            if errs:
                raise RuntimeError("lint: " + "; ".join(errs))
            mid = publish(spec, uid, dry="--no-publish" in args)
            if mid is None:
                return
            spec.pop("attempts", None)
            spec.pop("last_error", None)
            spec["media_id"] = mid
            spec["posted_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            (ROOT / "posts" / "posted" / p.name).write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
            p.unlink()
            print("published", spec["id"], mid)
        except Exception as e:
            failures += 1
            spec["attempts"] = spec.get("attempts", 0) + 1
            spec["last_error"] = str(e)[:500]
            dest = p
            if errs or spec["attempts"] >= MAX_ATTEMPTS:
                (ROOT / "posts" / "failed").mkdir(exist_ok=True)
                dest = ROOT / "posts" / "failed" / p.name
                p.unlink()
            dest.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
            print("FAILED", spec["id"], e, "->", dest.parent.name)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
