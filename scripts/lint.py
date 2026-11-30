"""Red-line checker for queued post specs. Exits 1 if any spec violates a rule.
It's a safety net, not a substitute for judgment: the weekly agent and the human approver still review.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = {"id", "slides", "caption", "hashtags", "scheduled_utc", "tags"}

BANNED = [
    # stock tips / advice (SEBI finfluencer safety)
    r"\b(buy|sell|accumulate|short)\s+(now|this|at|above|below|on dips?)\b",
    r"\btarget\s*(price)?\s*[:\-]?\s*(rs\.?|₹|inr)?\s*\d", r"\bstop\s*-?\s*loss\b\s*\d",
    r"\bmulti-?bagger\b", r"\bguaranteed\s+returns?\b", r"\bsure\s*shot\b", r"\bjackpot\s+stock\b",
    r"\b(intraday|options?)\s+tip", r"\bnot\s+financial\s+advice\s+but\s+buy\b",
    # politics / religion
    r"\b(bjp|congress|aap|modi|rahul gandhi|kejriwal|election|hindu|muslim|christian|sikh|temple|mosque)\b",
    # competitors / exam bodies by name
    r"\b(icai|cfa institute|garp|kaplan|schweser|wiley|unacademy|physics wallah|pw|mastermind)\b",
]

COMPETITOR_TAG_SUBSTR = ["icai", "cfainstitute", "garp", "kaplan", "schweser", "wiley", "unacademy",
                         "physicswallah", "mastermind"]


def text_of(spec):
    parts = [spec.get("caption", ""), " ".join(spec.get("hashtags", [])), spec.get("reel_hook", ""),
             " ".join(spec.get("collaborators", []))]
    for s in spec.get("slides", []):
        for v in s.values():
            if isinstance(v, str):
                parts.append(v)
            elif isinstance(v, list):
                parts.append(json.dumps(v, ensure_ascii=False))
    return "\n".join(parts).lower()


def check(spec):
    errs = []
    missing = REQUIRED - spec.keys()
    if missing:
        errs.append(f"missing fields {sorted(missing)}")
    if not 1 <= len(spec.get("slides", [])) <= 10:
        errs.append("slides must be 1-10")
    if len(spec.get("hashtags", [])) > 15:
        errs.append("too many hashtags (>15)")
    if len(spec.get("collaborators", [])) > 3:
        errs.append("max 3 collaborators")
    if len(spec.get("caption", "")) > 2000:
        errs.append("caption too long")
    for tag in spec.get("hashtags", []):
        low = tag.lower()
        for name in COMPETITOR_TAG_SUBSTR:
            if name in low:
                errs.append(f"hashtag names an institute/exam body: {tag}")
    for s in spec.get("slides", []):
        if s.get("template", spec.get("template")) == "meme":
            img = s.get("image", "")
            if not re.fullmatch(r"posts/assets/[\w-]+\.(jpg|jpeg|png)", img) or not (ROOT / img).is_file():
                errs.append(f"meme image must be an existing file in posts/assets/: {img!r}")
    t = text_of(spec)
    for pat in BANNED:
        m = re.search(pat, t)
        if m:
            errs.append(f"red-line match: '{m.group(0)}'")
    return errs


def main():
    bad = 0
    for p in sorted((ROOT / "posts" / "queue").glob("*.json")):
        errs = check(json.loads(p.read_text(encoding="utf-8")))
        if errs:
            bad += 1
            print(f"FAIL {p.name}: " + "; ".join(errs))
    print("lint:", "FAILED" if bad else "ok")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
