# ⚡ Quick Start — YouTube Analytics

## Что Работает Сейчас

✅ **Отчёты автоматически генерируются каждый понедельник в 10:00** (São Paulo)  
✅ **Отправляются в Telegram**  
✅ **Включают динамические рекомендации**  

## Запуск Вручную

```bash
cd ~/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 weekly_report_v2.py
```

## Пересчитать Данные (Игнорировать Кеш)

```bash
cd ~/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 weekly_report_v2.py --force
```

## Проверить Cron Job

```bash
openclaw cron list
```

Должен быть `youtube-weekly-report` с `enabled: true` и `nextRunAtMs` на следующий понедельник.

## Что Собирает Отчёт

- 👁 Просмотры, watch time, подписчики
- 🎬 Shorts vs Длинные видео (разбивка по просмотрам, watch time, топ-3)
- 📊 Sources трафика (откуда пришли зрители %)
- 🖼 CTR по источникам
- 👥 Engagement (лайки, комментарии, репосты)
- 📈 Week-over-week изменения (↑↓ если ≥5%)
- 🎯 3-5 actionable рекомендаций (динамические, на основе данных)

## Формат Отчёта

Telegram-пост без таблиц:
- **Жирные заголовки** для секций
- Эмодзи для читаемости
- Компактный список (не более 5 пунктов в каждой секции)
- Week-over-week стрелки ↑↓

## Где Хранятся Данные

```
~/.openclaw/workspace/projects/yt-analytics/
├── token.json          # OAuth refresh_token (не трогать)
└── data/weekly/
    ├── 2026-W11.json   # Прошлая неделя
    ├── 2026-W12.json   # Текущая неделя
    └── ...
```

## Если Что-то Не Работает

### Cron не запустился

```bash
openclaw cron status
```

### Нет данных в отчёте

```bash
python3 ~/.openclaw/workspace/skills/yt-weekly-report/scripts/list_reporting_jobs.py
```

Должны быть 3 Job'а: `channel_combined_a2`, `channel_traffic_source_a2`, `channel_basic_a2`.

### Token expired

```bash
cat ~/.openclaw/workspace/projects/yt-analytics/token.json
```

Если `refresh_token` есть, скрипт автоматически обновит. Если нет:

```bash
python3 ~/.openclaw/workspace/skills/yt-weekly-report/scripts/get_oauth_token.py
```

## Документация

- **Полная инструкция:** `references/setup-guide.md`
- **Описание скилла:** `SKILL.md`
- **Исходный код:** `scripts/weekly_report_v2.py`
- **Итоговый отчёт:** `~/.openclaw/workspace/memory/yt-analytics-setup.md`

---

**Готово к использованию! 🚀**
