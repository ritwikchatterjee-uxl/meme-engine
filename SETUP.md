# Finance meme page: how it works and how to set it up

## How it works (zero cost)
```
Weekly (Saturday)  Claude cloud task  ->  reads insights + strategy, writes 10-12 posts, renders, opens a PR
You                merge the PR on GitHub (phone app is fine)   <- approval gate; later auto_approve=true
Hourly             GitHub Actions     ->  publishes due posts via the official Instagram API
Daily              GitHub Actions     ->  pulls insights into data/insights.csv
Weekly (Monday)    GitHub Actions     ->  refreshes the 60-day Instagram token
```
Only the weekly run uses Claude tokens. Everything else is free GitHub Actions in a public repo.

## One-time setup (about 30 minutes)
1. **GitHub CLI**: `winget install GitHub.cli`, restart the terminal, then `gh auth login`.
2. **Instagram account**: sign up with the chosen handle. Profile > Settings > Account type and tools > **Switch to professional account** > **Creator** (category: "Entertainment" or "Education").
3. **Meta developer app**: on developers.facebook.com, choose Create app > Use case "Manage messaging & content on Instagram" (the Instagram API with Instagram Login) > Business type.
   - Instagram > API setup with Instagram login: add your IG account (it needs a role on the app, as Instagram tester). Accept the invite in the IG app: Settings > Website permissions / Apps and websites > Tester invites.
   - Generate an access token for your account, with permissions `instagram_business_basic`, `instagram_business_content_publish`, and `instagram_business_manage_insights`. Then exchange it for a long-lived (60-day) token. Claude can help with the exchange.
   - No App Review is needed because the app only manages your own account (Standard Access).
4. **Secrets** (repo > Settings > Secrets and variables > Actions):
   - `IG_ACCESS_TOKEN`: the long-lived token.
   - `GH_PAT`: a fine-grained personal access token for this repo only, with "Secrets: Read and write". This lets the token auto-refresh.
   - `IG_USER_ID` (optional).
5. **Weekly Claude task**: created with `/schedule` using `agent/weekly_prompt.md`.

Never paste tokens into files, issues or PRs. The repo is public.

## Day-to-day
- Approve: merge the weekly PR. To edit a post, change its JSON in the PR before merging.
- Pull a post: delete its file from `posts/queue/`.
- Post something now: Actions > publish > Run workflow > enter the post id.
- Go fully automatic: set `"auto_approve": true` in `config.json`.
