#!/usr/bin/env python3
"""
YouTube Weekly Report Generator
Generates weekly analytics report and saves data as JSON.
"""

import sys
import os

# Add lib to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

from auth import get_access_token
from data import (
    get_week_key, get_week_dates, load_week, save_week,
    get_previous_week, compare_metric
)

import json
import requests
import csv
import re
from datetime import datetime
from collections import defaultdict
from io import StringIO

CHANNEL_ID = 'YOUR_CHANNEL_ID_HERE'
SHORTS_THRESHOLD = 120  # seconds

def download_reporting_data(token, start_date, end_date):
    """
    Download 7 days of Reporting API data.
    Returns: {date: {combined: [...], traffic: [...], reach_ctr: [...]}}
    """
    headers = {'Authorization': f'Bearer {token}'}
    
    jobs = {
        'combined': '415bafc7-d790-4c81-bab2-f5342e8878be',
        'traffic': 'b20e7dc2-351c-4913-9989-111c2c157fec',
        'reach_ctr': '7520d3de-e29c-4898-bad6-e23f00ea0a00'
    }
    
    data_by_date = defaultdict(dict)
    
    # Get reports for each job
    for job_name, job_id in jobs.items():
        resp = requests.get(
            f'https://youtubereporting.googleapis.com/v1/jobs/{job_id}/reports',
            headers=headers,
            timeout=15
        )
        
        if resp.status_code != 200:
            print(f"⚠️ Failed to get {job_name} reports: {resp.status_code}", file=sys.stderr)
            continue
        
        reports = resp.json().get('reports', [])
        
        # Find and download each day's report
        for report in reports:
            report_date = report['startTime'][:10]
            
            if start_date <= report_date <= end_date:
                download_url = report.get('downloadUrl')
                if not download_url:
                    continue
                
                csv_resp = requests.get(download_url, headers=headers, timeout=30)
                
                if csv_resp.status_code == 200:
                    # Parse CSV
                    rows = list(csv.DictReader(StringIO(csv_resp.text)))
                    data_by_date[report_date][job_name] = rows
    
    return data_by_date

def get_analytics_data(token, start_date, end_date):
    """Get channel-level analytics (engagement, subs)."""
    headers = {'Authorization': f'Bearer {token}'}
    
    url = 'https://youtubeanalytics.googleapis.com/v2/reports'
    params = {
        'ids': f'channel=={CHANNEL_ID}',
        'startDate': start_date,
        'endDate': end_date,
        'metrics': 'views,estimatedMinutesWatched,subscribersGained,subscribersLost,shares,comments,likes,dislikes',
        'dimensions': 'day'
    }
    
    resp = requests.get(url, params=params, headers=headers, timeout=15)
    
    if resp.status_code != 200:
        raise Exception(f"Analytics API failed: {resp.status_code} {resp.text}")
    
    data = resp.json()
    rows = data.get('rows', [])
    
    # Aggregate totals
    totals = {
        'views': 0,
        'watch_minutes': 0,
        'subs_gained': 0,
        'subs_lost': 0,
        'shares': 0,
        'comments': 0,
        'likes': 0,
        'dislikes': 0
    }
    
    daily = []
    
    for row in rows:
        day_data = {
            'date': row[0],
            'views': row[1],
            'watch_minutes': row[2]
        }
        daily.append(day_data)
        
        totals['views'] += row[1]
        totals['watch_minutes'] += row[2]
        totals['subs_gained'] += row[3]
        totals['subs_lost'] += row[4]
        totals['shares'] += row[5]
        totals['comments'] += row[6]
        totals['likes'] += row[7]
        totals['dislikes'] += row[8]
    
    return totals, daily

def get_total_subscribers(token):
    """Get current total subscriber count via Data API v3."""
    headers = {'Authorization': f'Bearer {token}'}
    
    url = 'https://www.googleapis.com/youtube/v3/channels'
    params = {
        'part': 'statistics',
        'id': CHANNEL_ID
    }
    
    resp = requests.get(url, params=params, headers=headers, timeout=10)
    
    if resp.status_code != 200:
        print(f"⚠️ Cannot get subscriber count: {resp.status_code}", file=sys.stderr)
        return None
    
    items = resp.json().get('items', [])
    if not items:
        return None
    
    stats = items[0]['statistics']
    return int(stats.get('subscriberCount', 0))

def get_video_details(token, video_ids):
    """Get video titles and durations."""
    headers = {'Authorization': f'Bearer {token}'}
    
    details = {}
    
    # API limit: 50 videos per request
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i+50]
        
        url = 'https://www.googleapis.com/youtube/v3/videos'
        params = {
            'part': 'snippet,contentDetails',
            'id': ','.join(batch)
        }
        
        resp = requests.get(url, params=params, headers=headers, timeout=15)
        
        if resp.status_code != 200:
            continue
        
        items = resp.json().get('items', [])
        
        for item in items:
            video_id = item['id']
            title = item['snippet']['title']
            duration_str = item['contentDetails']['duration']
            
            # Parse PT1M30S format
            match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_str)
            if match:
                hours = int(match.group(1) or 0)
                minutes = int(match.group(2) or 0)
                seconds = int(match.group(3) or 0)
                total_seconds = hours * 3600 + minutes * 60 + seconds
            else:
                total_seconds = 0
            
            details[video_id] = {
                'title': title,
                'duration_sec': total_seconds
            }
    
    return details

def process_reporting_data(data_by_date):
    """Aggregate reporting data across the week."""
    # Aggregate views, watch time, traffic sources, CTR
    all_videos = defaultdict(lambda: {'views': 0, 'watch_minutes': 0})
    traffic_totals = defaultdict(int)
    ctr_totals = {'impressions': 0, 'clicks': 0}
    ctr_by_source = defaultdict(lambda: {'impressions': 0, 'clicks': 0})
    
    for date, data in data_by_date.items():
        # Combined stats
        if 'combined' in data:
            for row in data['combined']:
                video_id = row.get('video_id', '')
                views = int(row.get('views', 0))
                watch_min = float(row.get('watch_time_minutes', 0))
                
                all_videos[video_id]['views'] += views
                all_videos[video_id]['watch_minutes'] += watch_min
        
        # Traffic sources
        if 'traffic' in data:
            for row in data['traffic']:
                source = row.get('traffic_source_type', 'unknown')
                views = int(row.get('views', 0))
                traffic_totals[source] += views
        
        # CTR
        if 'reach_ctr' in data:
            for row in data['reach_ctr']:
                impressions = int(row.get('video_thumbnail_impressions', 0))
                ctr = float(row.get('video_thumbnail_impressions_ctr', 0))
                clicks = int(impressions * ctr) if ctr > 0 else 0
                source = row.get('traffic_source_type', 'unknown')
                
                ctr_totals['impressions'] += impressions
                ctr_totals['clicks'] += clicks
                
                ctr_by_source[source]['impressions'] += impressions
                ctr_by_source[source]['clicks'] += clicks
    
    return all_videos, traffic_totals, ctr_totals, ctr_by_source

def generate_report_data(week_key):
    """Generate full report data for a week."""
    start_date, end_date = get_week_dates(week_key)
    start_str = start_date.isoformat()
    end_str = end_date.isoformat()
    
    print(f"Generating report for {week_key} ({start_str} to {end_str})", file=sys.stderr)
    
    # Get access token
    token = get_access_token()
    
    # Download all data
    print("Downloading Reporting API data...", file=sys.stderr)
    reporting_data = download_reporting_data(token, start_str, end_str)
    
    print("Downloading Analytics API data...", file=sys.stderr)
    analytics_totals, daily_breakdown = get_analytics_data(token, start_str, end_str)
    
    print("Getting total subscriber count...", file=sys.stderr)
    total_subs = get_total_subscribers(token)
    
    # Process reporting data
    all_videos, traffic_totals, ctr_totals, ctr_by_source = process_reporting_data(reporting_data)
    
    # Get video details
    video_ids = list(all_videos.keys())
    print(f"Getting details for {len(video_ids)} videos...", file=sys.stderr)
    video_details = get_video_details(token, video_ids)
    
    # Split Shorts vs Long
    shorts_videos = []
    longs_videos = []
    
    for video_id, stats in all_videos.items():
        details = video_details.get(video_id, {'title': 'Unknown', 'duration_sec': 0})
        
        video_obj = {
            'id': video_id,
            'title': details['title'],
            'duration_sec': details['duration_sec'],
            'views': stats['views'],
            'watch_minutes': stats['watch_minutes']
        }
        
        if details['duration_sec'] <= SHORTS_THRESHOLD:
            shorts_videos.append(video_obj)
        else:
            longs_videos.append(video_obj)
    
    # Sort by views
    shorts_videos.sort(key=lambda x: x['views'], reverse=True)
    longs_videos.sort(key=lambda x: x['views'], reverse=True)
    
    # Aggregate
    shorts_views = sum(v['views'] for v in shorts_videos)
    shorts_watch = sum(v['watch_minutes'] for v in shorts_videos)
    longs_views = sum(v['views'] for v in longs_videos)
    longs_watch = sum(v['watch_minutes'] for v in longs_videos)
    
    # Best day
    best_day = max(daily_breakdown, key=lambda x: x['views']) if daily_breakdown else {'date': start_str, 'views': 0}
    
    # Traffic sources (decode)
    SOURCE_NAMES = {
        '0': 'Реклама',
        '3': 'Рекомендации YouTube',
        '5': 'Подписчики',
        '7': 'Прямой переход',
        '8': 'Уведомления',
        '17': 'Поиск YouTube',
        '24': 'Лента Shorts'
    }
    
    traffic_pct = {}
    total_traffic_views = sum(traffic_totals.values())
    for code, views in traffic_totals.items():
        name = SOURCE_NAMES.get(code, f'Прочее ({code})')
        pct = (views / total_traffic_views * 100) if total_traffic_views > 0 else 0
        traffic_pct[name] = round(pct, 1)
    
    # CTR by source
    ctr_by_source_clean = {}
    for code, data in ctr_by_source.items():
        if data['impressions'] > 0:
            name = SOURCE_NAMES.get(code, f'Прочее ({code})')
            ctr_pct = (data['clicks'] / data['impressions'] * 100)
            ctr_by_source_clean[name] = {
                'impressions': data['impressions'],
                'clicks': data['clicks'],
                'ctr': round(ctr_pct, 2)
            }
    
    # Build report data
    report = {
        "meta": {
            "week": week_key,
            "year": start_date.year,
            "period": {"start": start_str, "end": end_str},
            "generated_at": datetime.now().isoformat()
        },
        "channel": {
            "views": analytics_totals['views'],
            "watch_minutes": analytics_totals['watch_minutes'],
            "watch_hours": round(analytics_totals['watch_minutes'] / 60, 1),
            "subs_gained": analytics_totals['subs_gained'],
            "subs_lost": analytics_totals['subs_lost'],
            "total_subscribers": total_subs,
            "likes": analytics_totals['likes'],
            "dislikes": analytics_totals['dislikes'],
            "comments": analytics_totals['comments'],
            "shares": analytics_totals['shares']
        },
        "shorts": {
            "definition": f"duration ≤ {SHORTS_THRESHOLD} sec",
            "count": len(shorts_videos),
            "views": shorts_views,
            "watch_minutes": round(shorts_watch, 1),
            "watch_hours": round(shorts_watch / 60, 1),
            "videos": shorts_videos[:10]  # Top 10
        },
        "longs": {
            "definition": f"duration > {SHORTS_THRESHOLD} sec",
            "count": len(longs_videos),
            "views": longs_views,
            "watch_minutes": round(longs_watch, 1),
            "watch_hours": round(longs_watch / 60, 1),
            "videos": longs_videos[:10]
        },
        "daily": {
            "best_day": best_day['date'],
            "best_day_views": best_day['views'],
            "breakdown": daily_breakdown
        },
        "traffic": traffic_pct,
        "ctr": {
            "overall": round((ctr_totals['clicks'] / ctr_totals['impressions'] * 100), 2) if ctr_totals['impressions'] > 0 else 0,
            "impressions": ctr_totals['impressions'],
            "clicks": ctr_totals['clicks'],
            "by_source": ctr_by_source_clean
        }
    }
    
    return report

def generate_recommendations(current, previous=None):
    """Generate 3-5 actionable recommendations based on data."""
    recs = []
    channel = current['channel']
    shorts = current['shorts']
    longs = current['longs']
    traffic = current['traffic']
    ctr_data = current['ctr']
    
    # 1. Shorts average view time
    if shorts['views'] > 0:
        avg_sec = (shorts['watch_minutes'] / shorts['views']) * 60
        if avg_sec < 15:
            recs.append({
                'title': f'Shorts: средний просмотр {avg_sec:.0f}с — слишком мало',
                'action': 'Начинай с результата/кульминации в первые 2 секунды. Убери любые вступления.'
            })
        elif avg_sec < 30:
            recs.append({
                'title': f'Shorts: средний просмотр {avg_sec:.0f}с — есть куда расти',
                'action': 'Добавь визуальный хук в первый кадр (текст, движение, контраст). Тестируй формат "до/после".'
            })
    
    # 2. CTR analysis
    overall_ctr = ctr_data.get('overall', 0)
    if overall_ctr < 3:
        recs.append({
            'title': f'CTR {overall_ctr:.1f}% — ниже 3%, превью не цепляют',
            'action': 'Тестируй: крупное лицо с эмоцией + число + контрастный фон. Сравни CTR топ-видео с остальными.'
        })
    elif overall_ctr < 5:
        recs.append({
            'title': f'CTR {overall_ctr:.1f}% — средний, можно лучше',
            'action': 'A/B тест превью для топ-3 видео. Попробуй: меньше текста, больше контраста, эмоциональное лицо.'
        })
    
    # 3. Shorts vs Long balance
    total_views = channel['views']
    if total_views > 0:
        shorts_ratio = shorts['views'] / total_views * 100
        if shorts_ratio < 20 and shorts['count'] > 0:
            recs.append({
                'title': f'Shorts дают только {shorts_ratio:.0f}% просмотров',
                'action': 'Shorts — точка входа для новых зрителей. Делай 3-5 Shorts на каждое длинное видео, нарезая ключевые моменты.'
            })
        elif shorts_ratio > 80:
            recs.append({
                'title': f'Shorts дают {shorts_ratio:.0f}% просмотров — зависимость от формата',
                'action': 'Длинные видео приносят watch time и монетизацию. Добавь CTA в Shorts: "полное видео на канале".'
            })
    
    # 4. Subscriber growth
    subs_gained = channel['subs_gained']
    subs_lost = channel['subs_lost']
    if subs_gained > 0 and subs_lost / max(subs_gained, 1) > 0.3:
        recs.append({
            'title': f'Отток подписчиков высокий ({subs_lost} из +{subs_gained})',
            'action': 'Контент не попадает в ожидания подписчиков. Проверь: не уходят ли после определённого типа видео?'
        })
    
    if previous:
        prev_subs = previous.get('channel', {}).get('subs_gained', 0)
        if prev_subs > 0 and subs_gained > 0:
            subs_change = (subs_gained - prev_subs) / prev_subs * 100
            if subs_change < -30:
                recs.append({
                    'title': f'Прирост подписчиков упал на {abs(subs_change):.0f}%',
                    'action': 'Меньше людей подписывается — проверь, есть ли CTA "подписывайся" в видео и description.'
                })
    
    # 5. Traffic source insights
    recommendations_pct = traffic.get('Рекомендации YouTube', 0)
    shorts_feed_pct = traffic.get('Лента Shorts', 0)
    search_pct = traffic.get('Поиск YouTube', 0)
    
    if recommendations_pct > 50:
        recs.append({
            'title': f'Рекомендации = {recommendations_pct:.0f}% трафика — алгоритм работает',
            'action': 'Увеличивай session time: добавляй end screens, плейлисты, серии видео. Алгоритм награждает удержание.'
        })
    
    if search_pct > 15:
        recs.append({
            'title': f'Поиск = {search_pct:.0f}% — SEO работает',
            'action': 'Продолжай оптимизировать заголовки под поисковые запросы. Добавь timestamps и chapters.'
        })
    elif search_pct < 3 and total_views > 100:
        recs.append({
            'title': 'Поиск YouTube < 3% — видео не находят через поиск',
            'action': 'Оптимизируй заголовки: добавь ключевые слова, которые люди реально ищут. Используй vidIQ или TubeBuddy.'
        })
    
    # 6. Watch time per long video
    if longs['count'] > 0 and longs['views'] > 0:
        avg_watch_min_per_view = longs['watch_minutes'] / longs['views']
        if avg_watch_min_per_view < 2:
            recs.append({
                'title': f'Длинные видео: средний просмотр {avg_watch_min_per_view:.1f} мин — зрители уходят рано',
                'action': 'Начинай видео с самого ценного момента (hook). Первые 30 секунд решают всё.'
            })
    
    # 7. Engagement rate
    if total_views > 0:
        engagement_rate = (channel['likes'] + channel['comments'] + channel['shares']) / total_views * 100
        if engagement_rate < 2:
            recs.append({
                'title': f'Engagement {engagement_rate:.1f}% — мало взаимодействий',
                'action': 'Задавай вопрос в конце видео. Просьба "напиши в комментариях" работает лучше чем "поставь лайк".'
            })
    
    # 8. Best performing content pattern
    if shorts['videos'] and shorts['videos'][0]['views'] > 0:
        top_short = shorts['videos'][0]
        if top_short['views'] > shorts['views'] / max(shorts['count'], 1) * 2:
            recs.append({
                'title': f'Топ Short "{top_short["title"][:30]}..." в {top_short["views"]/max(shorts["views"]/max(shorts["count"],1),1):.1f}x от среднего',
                'action': 'Этот формат зашёл — сделай серию похожих. Повтори структуру, тему или визуальный стиль.'
            })
    
    # Limit to 5 recommendations, prioritize by relevance
    return recs[:5]


def format_report(current_week, previous_week=None):
    """Format report as Telegram-friendly text."""
    meta = current_week['meta']
    channel = current_week['channel']
    shorts = current_week['shorts']
    longs = current_week['longs']
    daily = current_week['daily']
    traffic = current_week['traffic']
    ctr = current_week['ctr']
    
    # Week-over-week comparisons
    views_change = compare_metric(current_week, previous_week, 'channel.views')
    hours_change = compare_metric(current_week, previous_week, 'channel.watch_hours')
    subs_change = compare_metric(current_week, previous_week, 'channel.subs_gained')
    
    # Format
    lines = []
    lines.append(f"📊 **Неделя {meta['period']['start']}–{meta['period']['end']}**")
    lines.append("")
    lines.append(f"👁 {channel['views']:,} просмотров {views_change['text']}")
    lines.append(f"⏱ {channel['watch_hours']:.1f}ч watch time {hours_change['text']}")
    
    # Subscriber line with total
    subs_total = channel.get('total_subscribers')
    if subs_total:
        lines.append(f"👥 +{channel['subs_gained']} подписчика {subs_change['text']} (всего: {subs_total}) | отписок: {channel['subs_lost']}")
    else:
        lines.append(f"👥 +{channel['subs_gained']} подписчика {subs_change['text']} (новых: +{channel['subs_gained']}, отписок: {channel['subs_lost']})")
    
    lines.append(f"🖼 {ctr['impressions']:,} показов | CTR {ctr['overall']:.2f}%")
    lines.append(f"💬 {channel['comments']} комментарий | 🔄 {channel['shares']} репостов | 👍 {channel['likes']} лайков | 👎 {channel['dislikes']} дизлайков")
    lines.append("")
    
    # Shorts
    shorts_pct = (shorts['views'] / channel['views'] * 100) if channel['views'] > 0 else 0
    shorts_avg_sec = (shorts['watch_minutes'] / shorts['views'] * 60) if shorts['views'] > 0 else 0
    
    lines.append(f"**🎬 Shorts** ({shorts['count']} видео, ≤2 мин)")
    lines.append(f"{shorts['views']:,} просм ({shorts_pct:.0f}%) | {shorts['watch_hours']:.1f}ч watch time | средний просмотр {shorts_avg_sec:.0f}с")
    lines.append("")
    lines.append("Топ-3:")
    for i, v in enumerate(shorts['videos'][:3], 1):
        lines.append(f"{i}. {v['title']} — {v['views']:,} 👁")
    lines.append("")
    
    # Longs
    longs_pct = (longs['views'] / channel['views'] * 100) if channel['views'] > 0 else 0
    
    lines.append(f"**📹 Длинные** ({longs['count']} видео, >2 мин)")
    lines.append(f"{longs['views']:,} просм ({longs_pct:.0f}%) | {longs['watch_hours']:.1f}ч watch time")
    lines.append("")
    lines.append("Топ-3:")
    for i, v in enumerate(longs['videos'][:3], 1):
        lines.append(f"{i}. {v['title']} — {v['views']:,} 👁")
    lines.append("")
    
    # Best day
    best_date = datetime.fromisoformat(daily['best_day'])
    day_names = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
    best_day_name = day_names[best_date.weekday()]
    
    lines.append(f"**📅 Лучший день:** {best_day_name} — {daily['best_day_views']:,} просмотров")
    lines.append("")
    
    # Traffic
    lines.append("**🚦 Откуда пришли:**")
    sorted_traffic = sorted(traffic.items(), key=lambda x: x[1], reverse=True)
    for i, (source, pct) in enumerate(sorted_traffic[:4], 1):
        lines.append(f"{i}. {source} — {pct:.1f}%")
    lines.append("")
    
    # CTR by source
    lines.append(f"**🖼 CTR по источникам** (общий {ctr['overall']:.2f}%)")
    lines.append("")
    sorted_ctr = sorted(ctr['by_source'].items(), key=lambda x: x[1]['ctr'], reverse=True)
    for i, (source, data) in enumerate(sorted_ctr[:5], 1):
        lines.append(f"{i}. {source} — {data['ctr']:.2f}% ({data['impressions']:,} показов)")
    lines.append("")
    
    # Dynamic recommendations based on data
    recs = generate_recommendations(current_week, previous_week)
    lines.append("**🎯 На следующую неделю:**")
    lines.append("")
    for i, rec in enumerate(recs, 1):
        lines.append(f"{i} · **{rec['title']}**")
        lines.append(rec['action'])
        lines.append("")
    
    return "\n".join(lines)

def main():
    """Main entry point."""
    try:
        force = '--force' in sys.argv
        
        # Get current week
        week_key = get_week_key()
        
        # Check if data already exists
        existing_data = load_week(week_key)
        
        if existing_data and not force:
            print(f"ℹ️ Using existing data for {week_key}", file=sys.stderr)
            current_data = existing_data
        else:
            print(f"📥 Generating new data for {week_key}", file=sys.stderr)
            current_data = generate_report_data(week_key)
            save_week(week_key, current_data)
            print(f"✅ Saved data for {week_key}", file=sys.stderr)
        
        # Load previous week
        prev_week_key = get_previous_week(week_key)
        prev_data = load_week(prev_week_key)
        
        if not prev_data:
            print(f"⚠️ No previous week data ({prev_week_key}), generating report without comparison", file=sys.stderr)
        
        # Format report
        report_text = format_report(current_data, prev_data)
        
        # Output (clean, no stderr noise)
        print(report_text)
        
        return 0
    
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc(file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
