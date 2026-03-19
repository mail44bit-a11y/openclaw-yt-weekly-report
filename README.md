# YouTube Weekly Report для OpenClaw

Еженедельный автоматический отчёт по YouTube Analytics с инсайтами и рекомендациями.

## Что это делает

Каждый понедельник в 10:00 присылает в Telegram отчёт с:

📊 Просмотры, watch time, подписчики (новые/отписки/всего)  
🎬 Shorts (≤2мин) vs 📹 Длинные (>2мин) — раздельная статистика  
👁 Топ-3 видео по просмотрам в каждой категории  
🚦 Источники трафика (откуда зрители)  
🖼 CTR по источникам (какие превью работают)  
💬 Engagement (лайки, комментарии, репосты, дизлайки)  
🎯 3-5 actionable рекомендаций на основе данных

Формат: жирные заголовки, эмодзи, компактно, БЕЗ markdown таблиц. Week-over-week со стрелками ↑↓ если изменение ≥5%.

## Требования

- OpenClaw установлен и настроен
- YouTube канал
- Google Cloud Project
- Python 3.8+

## Быстрый старт


## ✅ Integrity Verification (Recommended)

**Before installing, verify the skill hasn't been tampered with:**

```bash
# 1. Clone repository
git clone https://github.com/mail44bit-a11y/openclaw-yt-weekly-report.git yt-weekly-report
cd yt-weekly-report

# 2. Verify checksums
sha256sum -c SHA256SUMS
# All files should show "OK"

# 3. (Optional) Verify GPG signature for tagged releases
git tag -v v1.0.0
```

**If verification fails:**
- ❌ DO NOT INSTALL
- Report issue: https://github.com/mail44bit-a11y/openclaw-yt-weekly-report/issues

See [SECURITY.md](SECURITY.md) for full details.

---

### Шаг 1: Установка skill

```bash
cd /data/.openclaw/workspace/skills
git clone https://github.com/YOUR_USERNAME/openclaw-yt-weekly-report.git yt-weekly-report
cd yt-weekly-report
pip3 install -r requirements.txt
```

### Шаг 2: Google Cloud Setup

Нужны 3 API:

1. **YouTube Data API v3** — API key для публичных данных
2. **YouTube Analytics API** — OAuth для закрытой аналитики
3. **YouTube Reporting API** — jobs для CTR по превью

**📖 Подробная пошаговая инструкция:** [references/setup-guide.md](references/setup-guide.md) — ВСЕ шаги с детальными объяснениями, проверками и troubleshooting

**Быстрая версия:**

1. Создай проект в [Google Cloud Console](https://console.cloud.google.com)
2. Включи YouTube Data API v3
3. Создай API key → сохрани в `~/.openclaw/.env`:
   ```
   YOUTUBE_API_KEY="AIza..."
   ```
4. Включи YouTube Analytics API
5. Создай OAuth 2.0 Client ID (Desktop app)
6. Скачай credentials → добавь в `.env`:
   ```
   YT_CLIENT_ID="123...apps.googleusercontent.com"
   YT_CLIENT_SECRET="GOCSPX-..."
   ```
7. Запусти:
   ```bash
   python3 scripts/get_oauth_token.py
   ```
   Следуй инструкциям → получишь `token.json`

8. Включи YouTube Reporting API
9. Создай reporting jobs:
   ```bash
   python3 scripts/create_reporting_jobs.py
   ```

### Шаг 3: Настройка Channel ID

Узнай свой Channel ID:
- Способ 1: URL канала `youtube.com/channel/UCxxx...`
- Способ 2: Настройки канала → Дополнительные настройки
- Способ 3: Запусти `python3 scripts/get_channel_id.py`

Открой `scripts/lib/data.py` → замени `YOUR_CHANNEL_ID_HERE` на свой.

### Шаг 4: Тестовый запуск

```bash
python3 scripts/weekly_report_v2.py
```

Если всё ок → увидишь отчёт. Если ошибки → см. [Troubleshooting](#troubleshooting).

### Шаг 5: Cron job

Создай cron через OpenClaw:

```python
proxy_cron(
  action="add",
  job={
    "name": "YouTube Weekly Report",
    "schedule": {
      "kind": "cron",
      "expr": "0 10 * * 1",  # Понедельник 10:00
      "tz": "America/Sao_Paulo"  # Твой timezone
    },
    "sessionTarget": "isolated",
    "payload": {
      "kind": "agentTurn",
      "message": "Запусти еженедельный YouTube отчёт: выполни python3 /data/.openclaw/workspace/skills/yt-weekly-report/scripts/weekly_report_v2.py и отправь результат Илье в Telegram.",
      "model": "omniroute/cc/claude-sonnet-4-5-20250929",
      "timeoutSeconds": 300
    },
    "delivery": {
      "mode": "announce"
    }
  }
)
```

## Структура

```
skills/yt-weekly-report/
├── README.md                 # Этот файл
├── SKILL.md                  # OpenClaw skill description
├── QUICK-START.md            # Краткая инструкция
├── requirements.txt          # Python dependencies
├── scripts/
│   ├── weekly_report_v2.py   # Основной скрипт
│   ├── get_oauth_token.py    # OAuth setup
│   ├── create_reporting_jobs.py  # Reporting API setup
│   ├── list_reporting_jobs.py    # Проверка jobs
│   ├── get_channel_id.py     # Узнать Channel ID
│   └── lib/
│       ├── auth.py           # OAuth refresh
│       ├── analytics.py      # Analytics API
│       ├── reporting.py      # Reporting API
│       └── data.py           # Aggregation
├── templates/
│   └── weekly.md             # Шаблон отчёта
└── references/
    ├── setup-guide.md        # Подробная настройка
    └── example-report.md     # Пример отчёта

```

## Troubleshooting

### Token expired
```bash
python3 scripts/get_oauth_token.py
```

### Missing data
- Reporting API даёт данные с задержкой 1-2 дня (нормально)
- Первая неделя может быть incomplete

### 403 Forbidden
- Проверь OAuth scopes (youtube.readonly, yt-analytics.readonly)
- Проверь что OAuth consent в режиме "Published" (не "Testing")

### No CTR data
- OAuth consent должен быть "Published"
- Reporting jobs должны быть созданы (run `create_reporting_jobs.py`)

## Важно

- **OAuth Published mode обязателен** для CTR (Testing mode блокирует videoThumbnailImpressions)
- **Reporting jobs создаются один раз** (не каждую неделю)
- **Shorts ≤ 120 секунд**, Long > 120 секунд
- **Рекомендации actionable** (на основе данных, не общие советы)
- **Первый отчёт может быть неполным** (мало данных для сравнения)

## Лицензия

MIT

## Автор

Создано для OpenClaw Community

GitHub: [github.com/openclaw/openclaw](https://github.com/openclaw/openclaw)  
Docs: [docs.openclaw.ai](https://docs.openclaw.ai)
