---
name: yt-weekly-report
description: Weekly YouTube channel analytics report. Use when generating a weekly YouTube report, checking YouTube stats, analyzing channel performance, or when a cron job triggers the weekly report. Collects data via YouTube Analytics API and YouTube Data API v3, compares week-over-week, splits Shorts vs Long-form, and delivers a formatted Telegram message.
---

# YouTube Weekly Report

## Prerequisites

- YouTube Data API v3 key in `/data/.openclaw/.env` as `YOUTUBE_API_KEY`
- OAuth token with refresh_token in `/data/.openclaw/workspace/projects/yt-analytics/token.json`
- YouTube Analytics API + YouTube Reporting API enabled in Google Cloud Console
- Channel ID: `YOUR_CHANNEL_ID_HERE`

## When to Run

- **Weekly:** every Monday at 10:00 (America/Sao_Paulo) via cron
- **On demand:** when user asks for YouTube stats/report

## Report Flow

1. Auto-refresh OAuth token (built into script)
2. Download Reporting API data (7 days, 3 job types: reach_ctr, combined, traffic)
3. Pull Analytics API data (engagement: likes, comments, shares, subs)
4. Get total subscriber count via Data API v3
5. Get video details via Data API v3 (titles, durations)
6. Classify videos: **Shorts ≤ 120 sec**, **Long > 120 sec**
7. Load previous week data from JSON for comparison
8. Generate report from template
9. Save week data as JSON
10. Output to stdout (cron delivers to Telegram)

## Report Template

See `templates/weekly.md` for the canonical template.

Report uses these variables:
- Channel-level: views, watch_hours, subs_gained, subs_lost, total_subscribers, engagement
- Shorts/Long split: count, views, watch time, top videos
- Traffic sources breakdown
- CTR by source
- Week-over-week changes (↑↓ arrows)
- Actionable recommendations (5 items)

**New in v2:**
- Total subscriber count displayed (e.g., "всего: 198")
- "watch time" label (instead of just hours)
- Auto-refresh token on every run

## Formatting Rules (Telegram)

- Use **bold** for section headers
- No markdown tables — use lists
- No long horizontal lines (━━━)
- Arrows for comparison: ↑12% or ↓5%
- For retention change use "п" (пунктов): ↓8п
- Keep compact — no extra blank lines between items
- Emoji: 📊 👁 ⏱ 👥 🎬 📹 📅 🎯 ✅ ❌

## Action Items Logic

Generate 2-3 actionable recommendations based on:

- If Shorts retention dropped → suggest cutting result-first moments
- If Long retention <25% → suggest starting video with the outcome
- If Shorts→Long conversion is 0 → suggest CTA in description
- If CTR <3% → suggest testing thumbnails with numbers and contrast
- If best Short has specific pattern → name it and suggest more

## Data Storage

**Weekly reports:** `projects/yt-analytics/data/weekly/YYYY-WXX.json`

Each file contains complete week data. No separate history file — compare by loading previous week JSON.

**JSON Schema:** See `templates/report-schema.json` for full structure.

**Key principles:**
- **Shorts definition:** duration ≤ 120 seconds (2 minutes)
- **Long definition:** duration > 120 seconds
- Store complete video list with metadata (not just top 3)
- Include traffic source breakdown
- Include CTR by source (when available)
- Track engagement (likes, comments, shares)

**Week-over-week comparison:**
Load previous week file and calculate diffs. Show arrows only if change ≥5% (ignore noise).

## Token Management

Script automatically refreshes OAuth token before API calls using `scripts/lib/auth.py`.

Token file (`projects/yt-analytics/token.json`) contains:
- `refresh_token` — permanent (never expires)
- `access_token` — temporary (1 hour), auto-refreshed

No manual refresh needed.

## Known Issues

- `videoThumbnailImpressions` not available via Analytics API v2 — use Reporting API bulk reports
- Shorts don't have traditional CTR (swipe, not click) — CTR only relevant for Long videos
- `creatorContentType` dimension separates "shorts" vs "videoOnDemand" properly
- OAuth token expires every hour — always refresh before queries
- Google Reporting API bulk reports have 24-48h delay for first generation

## Monthly Deep Dive (1st Monday of month)

Aggregates 4-5 weeks of data by loading multiple weekly JSON files.

Additional sections:
- Month totals: views, subs, watch time
- Shorts vs Long ratio trend
- Best-performing video of the month
- Traffic source distribution
- Publishing pattern recommendations
- Algorithm neighbors (channels that refer traffic)
- Search queries analysis

Monthly report uses `templates/monthly.md` (to be created).

## Week-over-week Comparison

Compare these metrics:
- Channel: views, watch_hours, subs_gained
- Shorts: views, retention_avg, subs_gained
- Longs: views, watch_hours, subs_gained
- Traffic sources: shifts in distribution
- CTR: overall and by source

Format: `[value] [↑|↓][pct]%`

Only show arrow if change ≥5%.
