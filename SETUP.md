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
