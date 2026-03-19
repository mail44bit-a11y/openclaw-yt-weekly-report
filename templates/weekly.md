# YouTube Weekly Report Template

📊 **Неделя {start_date}–{end_date}**

👁 {views:,} просмотров {views_change}
⏱ {watch_hours:.1f}ч {watch_hours_change}
👥 +{subs_gained} подписчика {subs_change} (новых: +{subs_gained}, отписок: {subs_lost})
🖼 {impressions:,} показов | CTR {ctr:.2f}%
💬 {comments} комментарий | 🔄 {shares} репостов | 👍 {likes} лайков | 👎 {dislikes} дизлайков

**🎬 Shorts** ({shorts_count} видео, ≤2 мин)
{shorts_views:,} просм ({shorts_views_pct:.0f}%) | {shorts_watch_hours:.1f}ч | средний просмотр {shorts_avg_duration}с

Топ-3:
{shorts_top3}

**📹 Длинные** ({longs_count} видео, >2 мин)
{longs_views:,} просм ({longs_views_pct:.0f}%) | {longs_watch_hours:.1f}ч

Топ-3:
{longs_top3}

**📅 Лучший день:** {best_day} — {best_day_views:,} просмотров

**🚦 Откуда пришли:**
{traffic_sources}

**🖼 CTR по источникам** (общий {ctr:.2f}%)

{ctr_by_source}

_CTR подписчики = клики подписанных на канал
CTR Promoted = клики через бесплатные промо YouTube_

Лучший массовый: {best_ctr_source}

**🎯 На следующую неделю:**

{recommendations}

---

## Variables expected:

- `start_date`, `end_date` (YYYY-MM-DD)
- `views`, `watch_hours`, `subs_gained`, `subs_lost`
- `impressions`, `ctr`, `comments`, `shares`, `likes`, `dislikes`
- `shorts_count`, `shorts_views`, `shorts_views_pct`, `shorts_watch_hours`, `shorts_avg_duration`
- `longs_count`, `longs_views`, `longs_views_pct`, `longs_watch_hours`
- `best_day`, `best_day_views`
- `*_change` variables for week-over-week (e.g., `views_change` = "↑12%")
- `shorts_top3`, `longs_top3` (formatted list)
- `traffic_sources` (formatted list)
- `ctr_by_source` (formatted list)
- `best_ctr_source` (text)
- `recommendations` (numbered list)
