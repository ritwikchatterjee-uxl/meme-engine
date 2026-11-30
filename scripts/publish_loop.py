"""Stay awake and publish posts as they come due.

GitHub drops most scheduled runs (they arrive 5-11 h apart), so each run that does arrive polls the
queue for up to LOOP_MINUTES instead of checking once. Exits early when no slot falls in that window,
or when a manual publish run is waiting.
Each pass syncs with main first. It never publishes unless the sync (including pushing earlier
"posted" records) worked, because publishing from an out-of-date queue could double-post.
"""
import json, os, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from publish import STALE_HOURS  # noqa: E402

LOOP_MINUTES = int(os.environ.get("LOOP_MINUTES", "330"))
POLL_MINUTES = 10
FAIL_WAIT_MINUTES = 30  # back off after a failure so a short outage doesn't use up MAX_ATTEMPTS


def run(*cmd):
    return subprocess.run(cmd, cwd=ROOT).returncode == 0


def commit(path, msg):
    run("git", "add", "-A", path)
    if not run("git", "diff", "--cached", "--quiet"):
        run("git", "commit", "-qm", msg)


def sync():
    """Pull main and push any local commits. True only if both worked."""
    for _ in range(3):
        if run("git", "pull", "--rebase", "-q", "origin", "main") and run("git", "push", "-q", "origin", "HEAD:main"):
            return True
        run("git", "rebase", "--abort")  # clears a conflicted rebase, if any
        time.sleep(5)
    return False


def has_work(now, until):
    """Is any queued post still publishable between now and `until`?"""
    oldest = now - timedelta(hours=STALE_HOURS)
    for p in (ROOT / "posts" / "queue").glob("*.json"):
        s = json.loads(p.read_text(encoding="utf-8"))["scheduled_utc"]
        if oldest <= datetime.fromisoformat(s.replace("Z", "+00:00")) <= until:
            return True
    return False


def manual_run_waiting():
    for status in ("pending", "queued"):
        r = subprocess.run(["gh", "run", "list", "-w", "publish.yml", "-e", "workflow_dispatch", "-s", status,
                            "--json", "databaseId"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0 and json.loads(r.stdout or "[]"):
            return True
    return False


def wait(minutes, deadline):
    """Sleep, checking each minute. Returns True if a manual run wants the lock."""
    end = min(time.time() + minutes * 60, deadline.timestamp())
    while time.time() < end:
        if manual_run_waiting():
            return True
        time.sleep(max(0, min(60, end - time.time())))
    return False


def main():
    deadline = datetime.now(timezone.utc) + timedelta(minutes=LOOP_MINUTES)
    failed = False
    while True:
        ok = sync()
        if ok:
            ok = run(sys.executable, "scripts/render.py")
            commit("posts/images", "render images")
            ok = sync() and ok
        if ok:
            ok = run(sys.executable, "scripts/publish.py")
            commit("posts", "published post(s)")
            if not sync():
                ok = False
                print("could not push posted state; will retry before publishing again", flush=True)
        failed = failed or not ok
        now = datetime.now(timezone.utc)
        if now >= deadline:
            break
        if ok and not has_work(now, deadline):
            print("no slots left in this window", flush=True)
            break
        if wait(POLL_MINUTES if ok else FAIL_WAIT_MINUTES, deadline):
            print("manual run waiting; handing over", flush=True)
            break
    if not sync():
        failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
