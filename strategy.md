# Page strategy (living document, updated by the weekly agent run)

## Positioning
An independent finance meme page for people who suffer through finance: CFA, FRM and CA candidates, economics students, and Indian retail traders and investors. The tone is "we are all in this together, and the market humbles everyone." It is self-deprecating and smart, and it rewards insiders who get the jargon. Inspiration (format and energy only, never copy): Volateality, wallstbets.

The voice is a tired but witty finance student or analyst. It mixes English and Hinglish (about 60/40). Use Hinglish for CA life, Dalal Street, desi family and hostel life. Use English for CFA/FRM curriculum and global markets jokes.

## Content pillars (target weekly mix)
| Pillar | Share | Examples |
|---|---|---|
| exam-pain (CFA/FRM/CA prep, results, attempts) | 35% | "Day 1 vs day 90 of CFA L1 prep", "CA inter result day" |
| market-humbling (retail trading life, F&O losses, SIP stoicism) | 25% | portfolio charts, "added more on the dip" |
| jargon-as-life (finance concepts applied to life) | 20% | "my sleep has negative convexity", "relationship duration risk" |
| work-life (analyst, IB, audit, articleship, Excel) | 15% | articleship stipend, Ctrl+Shift+L, deadlines |
| topical (budget day, RBI policy, results season, exam dates) | 5–10% | timed to events, never political |

## Formats (templates in scripts/render.py)
- `tweet`: one-liner text post in the page's voice. Fastest to make, highly shareable.
- `versus`: expectation vs reality, L1 me vs L3 me.
- `chart`: a fake price chart annotated with life events. This is the signature format.
- `terminal`: a Bloomberg-style ticker of absurd assets ("MY_SANITY -42%").
- `quote`: a big bold statement, a textbook-definition parody.
- Carousels: 2–5 slides on one theme. These get the most saves and shares.
- Reels: later (phase 2), once static formats show what works.

## Cadence (set 2026-11-28 by the strategist; reviewed weekly)
- **4 feed posts a day (28 a week).** At least 1.5 hours between posts; the publisher enforces this.
- Slots (IST to UTC): 12:30 = 07:00 (lunch scroll), 17:30 = 12:00 (commute), 20:30 = 15:00 (prime time), 22:30 = 17:00 (late-night student scroll).
- At least 3 carousels a week, all in the 20:30 slot. Put the day's strongest post at 20:30 or 22:30.
- Never post the same template twice in a row. Rotate pillars through the day.
- Why 4 and not 6:
  - Joke quality is the scarce resource. A weak meme gets scrolled past, and that signal hurts the next post's distribution.
  - At 0 followers, each post competes with our own other posts for the same initial test audience.
  - 28 a week keeps the weekly Claude run inside the token budget.
  - This volume is still at the high end of what top meme pages post.
- Rules for changing it (the weekly review applies them):
  - **Scale to 5–6 a day** when, for 2 straight weeks, the bottom quartile of posts still gets 50% or more of the median reach, and shares+saves per reach is not falling.
  - **Cut to 3 a day** when average reach per post falls more than 30% week on week for 2 weeks while total reach is flat.
- **Plus 1 Reel a day at 14:30 IST (09:00 UTC), started 2026-11-29.** Each Reel re-cuts an already-approved meme from an earlier day as a 9:16 video (`scripts/make_reels.py`, `scripts/reel.py`), with a short `reel_hook` line on top. Why: at 0 followers, feed posts reach almost nobody, and Reels are the surface Instagram shows to non-followers. Pick the source by best (shares + saved) / reach once there's data; until then, carousels and charts first.
- Later: daily Stories resharing the best post (the API supports Stories), and original Reels (not re-cuts) once re-cuts show which topics travel.

## Trend structures (added 2026-12-01, the owner's request)
Borrow a trend's *structure* when it helps reach, and rebuild it with our own templates. Its images only under red line 5; never its clips or audio in the automated pipeline.
- Limit: 2-4 posts a week, and only where the finance joke works for someone who has never seen the trend. Tag them `"trend": "<name>"` inside `tags`.
- Never use trends built on politics, religion, tragedies, or real people's private lives.
- Trends go stale within about 2 weeks. Drop any older than that.
- Reels: the trend's structure can go in `reel_hook`. Reels stay silent re-cuts; trending audio isn't supported by this pipeline.
- Live list (the owner or a chat session updates it; the weekly run only reads it):
  - Evergreen: POV one-liner; "They don't know..."; overheard client/advisor dialogue; starter pack as a list.
  - "Jason Duval method" (seen 2026-11-25 onward, stale by about 2026-12-12): someone talks at length, the reply is one flat word ("ok", "yeah"). `versus` template.

## Reels posted by hand (added 2026-12-01)
The owner posts 1-2 Reels a week by hand, adding trending audio in the Instagram app. Do not re-cut the sources below. The pipeline doesn't track these Reels.
- Fri Dec 4: source 2026-12-03-t. Mon Dec 7: source 2026-12-06-t.
- Week after next (Dec 21-27): sources 2026-12-04-3 (ceteris paribus quote) and 2026-12-07-2 (FRM VaR tweet). Do not re-cut these.
- Each weekly run picks 2 published, not-yet-re-cut sources for the week after next, adds them here, and lists hooks and captions in the PR. The videos are built afterwards, on the owner's PC.

## Captions and hashtags
- Captions: 1–2 lines with a hook or question that invites comments ("Tag the friend who..."). Add the 3–6 word Hinglish punchline where it fits.
- Hashtags: 5–8 per post, mixing niche (#cfalevel1 #frm #castudents #cainter) with mid-size tags (#stockmarketindia #financememes #dalalstreet). No banned or spammy tags. The weekly run rotates them.

## Hard red lines (scripts/lint.py enforces part of this)
1. No stock tips or calls. Never imply buying or selling a specific security, no target prices, no "multibagger" or "guaranteed returns". Generic market jokes are fine. Naming an index (Nifty, Sensex) as a joke subject is fine; naming a stock as a recommendation is never fine. (This protects the page under SEBI's finfluencer rules.)
2. No politics or religion. Budget-day jokes stay about personal finance pain, never about parties or politicians.
3. No competitor jabs. Never mock specific coaching institutes, faculty or exam bodies (CFA Institute, GARP, ICAI) by name. Jokes about the exams themselves are fine.
4. Defamation guard. Public figures may appear only through their actual, real public statements. Never invent quotes. No private individuals.
5. No real brand logos. Meme images (owner's decision, 2026-12-01): allowed only when the owner has put the file in `posts/assets/`, used with the `meme` template, at most 2 a week, always with our own joke text on top. The agent never downloads or screenshots images itself. Never: another page's finished meme, watermarks, politicians, private individuals, AI-made faces of real people, or an image implying a person or brand endorses us. If Instagram removes one or sends a copyright notice, stop using images and tell the owner.
6. If the page later becomes a soft funnel, every promotional post must carry a clear "#ad" / "Collab" disclosure (ASCI rules).

## Growth playbook (organic only, no bots)
- Post consistently. Engagement in the first hour matters, so post at the defined slots.
- Carousels and relatable "tag a friend" hooks drive shares, and shares drive reach.
- Around exam windows (CFA: Feb/May/Aug/Nov; FRM: May/Nov; CA: May/Sep/Jan), increase exam-pain content.
- Reels daily (see Cadence). These are the main non-follower reach lever.
- Collab posts with similar-sized pages: the human does the outreach (DM drafts in `growth/playbook.md`); once a page agrees, add `"collaborators": ["their_handle"]` to the spec and the post appears on both profiles.
- The human's daily 15 minutes (see `growth/playbook.md`): comment genuinely and early on posts from bigger finance meme pages, reply to every comment on our posts in the first hour, and share the day's best post to Stories.
- Never use auto-follow, auto-like, auto-comment, auto-DM, or follow/unfollow. They get accounts banned.

## Learnings log (the weekly agent appends here; newest first)
- 2026-12-09 (week-3 plan, 12-18 Dec): Data (37 posts, 6 days): feed posts reach 0-3 each (0 saves, 0 shares), so no pillar/format/language signal; account followers rose with Reel reach. Reels reach 48-148 (views 65-212), ~100x feed posts; only 2 shares total (Reels 11-29-r, 12-01-r, both ~1 share). Reel reach is trending down (148 -> 98 -> 48 on 12-08), so watch it.
- 2026-12-09: Followers 8 -> 37 over 12-02..12-09 (+29), mostly after Reels; follows can't be attributed per post. Keep 1 Reel a day. Feed stays 4/day (scale rule needs 2 weeks with bottom-quartile reach >=50% of median; not met, median is ~1).
- 2026-12-09: Publisher lag problem: cron runs late (07:00 UTC posts went out at ~10:55 UTC), the 1.5h min-gap pushes later slots behind, and the 17:00 UTC post is skipped as stale (>4h) on some days. 11 feed posts and 3 Reels went stale in the queue; rescheduled the 11 feed posts into 12-18 Dec and dropped the 3 stale Reels (re-planned with new sources) plus the 12-03-t "Jason Duval" versus (trend goes stale ~12-12). If skips continue, consider 3/day or a more frequent publish cron.
- 2026-12-09: Mix for 12-18 Dec (28 feed): exam-pain 9, work-life 7, market-humbling 6, jargon-as-life 5, topical 1 (advance-tax day, 15 Dec; topical is low because no other dated event fits, and CFA/FRM Nov results dates are unconfirmed). 4 carousels at 20:30 IST. Experiments (~20%): purchasing-power chart, appraisal terminal, SIP-emotion chart, L1-vs-L3 versus, three new carousels (CFA study group, Papa's investment advice, audit characters).
- 2026-11-28 (week-2 plan, 5-11 Dec): Still no usable data: 2 posts live, all metrics 0, 0 followers (insights likely not yet pulled). Treating everything as a weak signal; keeping the full pillar/format mix, no cadence change (stay at 4/day).
- 2026-11-28: Mix for 5-11 Dec: exam-pain 9, market-humbling 7, jargon 5, work-life 5, topical 2 (wedding season, advance tax 15 Dec). 4 carousels at 20:30 IST. Experiments (~20%): "expiry day characters" and "Excel errors as colleagues" carousels, a "mock scores" terminal.
- 2026-11-28: Terminal template titles clip beyond ~24 chars with the "| LIVE" suffix; keep them short.
- 2026-11-28: Page launched. There's no data yet. Hypothesis: `chart` and exam-pain carousels will lead on saves and shares.
