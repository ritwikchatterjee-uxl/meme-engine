# Finance meme page: how it works and how to set it up

## How it works (zero cost)
```
Weekly (Wed 10:00 IST) Claude cloud task  ->  reads insights + strategy, writes the week's posts (currently 28, 4/day), renders, opens a PR
You                merge the PR on GitHub (phone app is fine)   <- approval gate; later auto_approve=true
All day            GitHub Actions     ->  publishes due posts via the official Instagram API
Daily              GitHub Actions     ->  pulls insights into data/insights.csv
Daily              GitHub Actions     ->  health check (token still valid? any missed slots or failed posts?)
```
Only the weekly run uses Claude tokens. Everything else is free GitHub Actions in a public repo.

## One-time setup (done 2026-11-28)
- Instagram @margin.of.suffering is a Creator account. IG user id: 17841469241129271.
- The Meta developer app "MoS Publisher" (id 1923651302379016) is in Development mode. There's no App Review, because the app only manages our own account.
- The business portfolio "Margin of Suffering" (id 1113565484836414) owns the IG account.
- The system user `mos-publisher-bot` has Content and Insights access on the IG account. Its token never expires and has three scopes: instagram_basic, instagram_content_publish and instagram_manage_insights.
- The API host is graph.facebook.com (v27.0). Meta no longer offers "Instagram API with Instagram Login" for new apps.
- GitHub secrets: `IG_ACCESS_TOKEN` and `IG_USER_ID`.
- If the token is ever revoked, go to Business Settings > System users > mos-publisher-bot > Generate token, pick the same 3 scopes and expiry Never, then update the secret. The daily health-check workflow goes red if this happens.

## Day-to-day
- Approve: merge the weekly PR. To edit a post, change its JSON in the PR before merging.
- Pull a post: delete its file from `posts/queue/`.
- Post something now: Actions > publish > Run workflow > enter the post id.
- Go fully automatic: set `"auto_approve": true` in `config.json`.

## Publish trigger (cron-job.org)
GitHub's own schedule starts the publisher only about twice a day at random times, so slots get missed.
A free cron-job.org job starts it every 30 minutes instead. A run with nothing due ends in ~15 s.
GitHub's schedule stays as a backup.

1. GitHub > Settings > Developer settings > Fine-grained tokens > Generate new token.
   Name `cron-job-publish`, Repository access: Only `meme-engine`, Permissions: Actions = Read and write
   (nothing else). Expiry: the longest offered; put a reminder in the calendar a week before it ends.
2. cron-job.org > Create cronjob:
   - URL: `https://api.github.com/repos/ritwikchatterjee-uxl/meme-engine/actions/workflows/publish.yml/dispatches`
   - Schedule: every 30 minutes, at minutes 1 and 31.
   - Advanced > Request method: POST. Headers: `Authorization: Bearer <token>`,
     `Accept: application/vnd.github+json`, `Content-Type: application/json`. Body: `{"ref":"main"}`
   - Treat 204 as success; turn on failure notifications.
3. Second job (needed: GitHub's own daily health-check schedule has fired ~18 h late): once a day at 09:00 IST (03:30 UTC), same headers and body, URL ending `health-check.yml/dispatches`.

Missed posts: anything more than 4 h late moves to the next free 10:30 IST slot (`missed_utc` keeps the
original), and the health check goes red for 24 h. Date-bound posts (pillar `topical` or `"dated": true`) go to posts/failed/ instead. A post still queued 4 h late means the trigger is down.
