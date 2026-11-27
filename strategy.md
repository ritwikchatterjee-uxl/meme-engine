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

## Cadence (tripled on 2026-11-28, at the owner's request)
- 6 feed posts a day, 42 a week. At least 2 hours between posts; the publisher enforces this.
- Slots (IST to UTC): 08:30 = 03:00, 11:30 = 06:00, 14:00 = 08:30, 17:30 = 12:00, 20:00 = 14:30, 22:30 = 17:00.
- Put carousels and the strongest post of the day in the 20:00 or 22:30 slot.
- Never post the same template twice in a row. Rotate pillars through the day.
- Risk to watch: at this volume, reach per post may fall. If average reach per post drops more than 30% for two straight weeks while total reach stays flat, cut back to 4 a day and record that in the Learnings log.

## Captions and hashtags
- Captions: 1–2 lines with a hook or question that invites comments ("Tag the friend who..."). Add the 3–6 word Hinglish punchline where it fits.
- Hashtags: 5–8 per post, mixing niche (#cfalevel1 #frm #castudents #cainter) with mid-size tags (#stockmarketindia #financememes #dalalstreet). No banned or spammy tags. The weekly run rotates them.

## Hard red lines (scripts/lint.py enforces part of this)
1. No stock tips or calls. Never imply buying or selling a specific security, no target prices, no "multibagger" or "guaranteed returns". Generic market jokes are fine. Naming an index (Nifty, Sensex) as a joke subject is fine; naming a stock as a recommendation is never fine. (This protects the page under SEBI's finfluencer rules.)
2. No politics or religion. Budget-day jokes stay about personal finance pain, never about parties or politicians.
3. No competitor jabs. Never mock specific coaching institutes, faculty or exam bodies (CFA Institute, GARP, ICAI) by name. Jokes about the exams themselves are fine.
4. Defamation guard. Public figures may appear only through their actual, real public statements. Never invent quotes. No private individuals.
5. No real brand logos or copyrighted meme images. All visuals are our own templates.
6. If the page later becomes a soft funnel, every promotional post must carry a clear "#ad" / "Collab" disclosure (ASCI rules).

## Growth playbook (organic only, no bots)
- Post consistently. Engagement in the first hour matters, so post at the defined slots.
- Carousels and relatable "tag a friend" hooks drive shares, and shares drive reach.
- Around exam windows (CFA: Feb/May/Aug/Nov; FRM: May/Nov; CA: May/Sep/Jan), increase exam-pain content.
- Phase 2 (after about 30 posts): Reels made from slideshows of the best static posts, plus collab posts with similar-sized pages. The user does the outreach; the agent drafts the DMs.
- Never use auto-follow, auto-like, auto-comment, auto-DM, or follow/unfollow. They get accounts banned.

## Learnings log (the weekly agent appends here; newest first)
- 2026-11-28: Page launched. There's no data yet. Hypothesis: `chart` and exam-pain carousels will lead on saves and shares.
