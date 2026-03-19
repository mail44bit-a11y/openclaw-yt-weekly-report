# Пошаговая инструкция: Настройка YouTube Analytics API

## Шаг 1: YouTube Data API v3 (простой API key)

YouTube Data API v3 используется для получения базовой информации о видео (названия, длительность, общее количество подписчиков).

### 1.1 Создать проект в Google Cloud Console

1. Перейди на https://console.cloud.google.com/
2. Нажми **"Select a project"** → **"New Project"**
3. Название: `youtube-analytics-bot`
4. Нажми **"Create"**

### 1.2 Включить YouTube Data API v3

1. В меню слева: **"APIs & Services"** → **"Library"**
2. Найди **"YouTube Data API v3"**
3. Нажми **"Enable"**

### 1.3 Создать API Key

1. В меню слева: **"APIs & Services"** → **"Credentials"**
2. Нажми **"+ CREATE CREDENTIALS"** → **"API key"**
3. Скопируй созданный ключ (например: `AIzaSyC...xYZ`)
4. (Опционально) Нажми на ключ → **"Restrict Key"** → выбери **"YouTube Data API v3"** → Save

### 1.4 Сохранить API key

```bash
echo 'YOUTUBE_API_KEY="AIzaSyC...xYZ"' >> /data/.openclaw/.env
```

Замени `AIzaSyC...xYZ` на свой ключ.

---

## Шаг 2: YouTube Analytics API + Reporting API (OAuth)

YouTube Analytics API и YouTube Reporting API требуют OAuth 2.0 авторизации, потому что дают доступ к приватной аналитике канала.

### 2.1 Включить YouTube Analytics API

1. В Google Cloud Console: **"APIs & Services"** → **"Library"**
2. Найди **"YouTube Analytics API"**
3. Нажми **"Enable"**

### 2.2 Включить YouTube Reporting API

1. В **"Library"** найди **"YouTube Reporting API"**
2. Нажми **"Enable"**

### 2.3 Создать OAuth Consent Screen

1. В меню слева: **"APIs & Services"** → **"OAuth consent screen"**
2. Выбери **"External"** (если у тебя нет Google Workspace)
3. Нажми **"Create"**

Заполни:

- **App name:** `YouTube Analytics Bot`
- **User support email:** твой email
- **Developer contact:** твой email
- Остальное можно оставить пустым

4. Нажми **"Save and Continue"**

### 2.4 Добавить Scopes

1. На странице **"Scopes"** нажми **"Add or Remove Scopes"**
2. Отметь эти scopes:
   - `https://www.googleapis.com/auth/youtube.readonly`
   - `https://www.googleapis.com/auth/yt-analytics.readonly`
3. Нажми **"Update"** → **"Save and Continue"**

### 2.5 Добавить Test Users

1. На странице **"Test users"** нажми **"+ Add Users"**
2. Введи email аккаунта владельца YouTube канала
3. Нажми **"Save and Continue"**

### 2.6 Создать OAuth Client ID

1. В меню слева: **"APIs & Services"** → **"Credentials"**
2. Нажми **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. Application type: **"Desktop app"**
4. Name: `youtube-analytics-desktop`
5. Нажми **"Create"**

Скачай JSON файл с credentials:

- Нажми на иконку **Download** (справа от созданного Client ID)
- Сохрани файл как `client_secret.json`

### 2.7 Извлечь Client ID и Client Secret

Открой скачанный `client_secret.json`:

```json
{
  "installed": {
    "client_id": "123456789-abcdefg.apps.googleusercontent.com",
    "client_secret": "GOCSPX-aBcDeFgHiJkLmNoPqRsTuVwXyZ",
    ...
  }
}
```

Скопируй `client_id` и `client_secret`.

### 2.8 Сохранить в .env

```bash
cat >> /data/.openclaw/.env << 'EOF'
YT_CLIENT_ID="123456789-abcdefg.apps.googleusercontent.com"
YT_CLIENT_SECRET="GOCSPX-aBcDeFgHiJkLmNoPqRsTuVwXyZ"
EOF
```

Замени на свои значения.

---

## Шаг 3: Получить Refresh Token (OAuth)

Чтобы скрипт работал автоматически без твоего участия, нужно один раз получить `refresh_token` (постоянный токен, который не истекает).

### 3.1 Создать директорию для токена

```bash
mkdir -p /data/.openclaw/workspace/projects/yt-analytics
```

### 3.2 Запустить OAuth Flow (интерактивно)

Я создам Python скрипт для получения токена:

```bash
cd ~/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 get_oauth_token.py
```

Скрипт:
1. Откроет URL в браузере
2. Попросит тебя войти в Google аккаунт владельца канала
3. Попросит разрешить доступ
4. Вернёт код, который нужно вставить в терминал
5. Сохранит `refresh_token` в `projects/yt-analytics/token.json`

### 3.3 Скрипт get_oauth_token.py

Создам скрипт сейчас:

```python
#!/usr/bin/env python3
"""
Get OAuth refresh_token for YouTube Analytics API.
Run once to authorize and save token.json
"""

import os
import sys
import json
from urllib.parse import urlencode

# Load .env
env = {}
env_path = '/data/.openclaw/.env'
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if '=' in line and not line.startswith('#'):
                key, val = line.split('=', 1)
                env[key] = val.strip('"').strip("'")

CLIENT_ID = env.get('YT_CLIENT_ID')
CLIENT_SECRET = env.get('YT_CLIENT_SECRET')

if not CLIENT_ID or not CLIENT_SECRET:
    print("❌ YT_CLIENT_ID или YT_CLIENT_SECRET не найдены в /data/.openclaw/.env")
    sys.exit(1)

SCOPES = [
    'https://www.googleapis.com/auth/youtube.readonly',
    'https://www.googleapis.com/auth/yt-analytics.readonly'
]

REDIRECT_URI = 'urn:ietf:wg:oauth:2.0:oob'

# Step 1: Generate authorization URL
auth_url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode({
    'client_id': CLIENT_ID,
    'redirect_uri': REDIRECT_URI,
    'response_type': 'code',
    'scope': ' '.join(SCOPES),
    'access_type': 'offline',
    'prompt': 'consent'
})

print("\n📋 Шаг 1: Открой эту ссылку в браузере:\n")
print(auth_url)
print("\n")

# Step 2: Get authorization code
auth_code = input("📥 Вставь код авторизации сюда: ").strip()

if not auth_code:
    print("❌ Код не введён")
    sys.exit(1)

# Step 3: Exchange code for tokens
import requests

resp = requests.post('https://oauth2.googleapis.com/token', data={
    'client_id': CLIENT_ID,
    'client_secret': CLIENT_SECRET,
    'code': auth_code,
    'redirect_uri': REDIRECT_URI,
    'grant_type': 'authorization_code'
}, timeout=15)

if resp.status_code != 200:
    print(f"❌ Ошибка получения токена: {resp.status_code}")
    print(resp.text)
    sys.exit(1)

tokens = resp.json()

# Step 4: Save tokens
token_data = {
    'access_token': tokens['access_token'],
    'refresh_token': tokens['refresh_token'],
    'expires_in': tokens['expires_in'],
    'token_type': tokens['token_type'],
    'scope': tokens['scope'],
    'created_at': tokens.get('created_at'),
    'updated_at': None
}

token_path = '/data/.openclaw/workspace/projects/yt-analytics/token.json'
os.makedirs(os.path.dirname(token_path), exist_ok=True)

with open(token_path, 'w') as f:
    json.dump(token_data, f, indent=2)

print(f"\n✅ Токен сохранён: {token_path}")
print(f"🔑 Refresh token: {tokens['refresh_token'][:20]}...")
print("\nГотово! Теперь можно запускать weekly_report_v2.py")
```

---

## Шаг 4: YouTube Reporting API (bulk reports)

YouTube Reporting API автоматически генерирует bulk отчёты каждый день. Они содержат подробные метрики, включая CTR по превью.

### 4.1 Создать Reporting Jobs (один раз)

После получения OAuth токена нужно создать 3 типа отчётов:

1. **Combined report** (channel_combined_a2) — просмотры, watch time по видео
2. **Traffic sources** (channel_traffic_source_a2) — откуда пришли зрители
3. **Reach & CTR** (channel_basic_a2) — показы превью, CTR

Reporting jobs создаются один раз и работают постоянно. Google автоматически генерирует новые отчёты каждый день.

### 4.2 Скрипт для создания jobs

Создам скрипт `create_reporting_jobs.py`:

```python
#!/usr/bin/env python3
"""
Create YouTube Reporting API jobs (run once).
"""

import sys
import os

# Add lib to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

from auth import get_access_token
import requests

REPORT_TYPES = [
    {
        'name': 'channel_combined_a2',
        'description': 'Combined channel stats (views, watch time)'
    },
    {
        'name': 'channel_traffic_source_a2',
        'description': 'Traffic sources breakdown'
    },
    {
        'name': 'channel_basic_a2',
        'description': 'Reach and CTR metrics'
    }
]

def create_job(token, report_type, description):
    """Create a reporting job."""
    headers = {'Authorization': f'Bearer {token}'}
    
    resp = requests.post(
        'https://youtubereporting.googleapis.com/v1/jobs',
        headers=headers,
        json={
            'reportTypeId': report_type,
            'name': description
        },
        timeout=15
    )
    
    if resp.status_code == 200:
        job = resp.json()
        print(f"✅ Created job: {job['name']} (ID: {job['id']})")
        return job['id']
    elif resp.status_code == 409:
        print(f"ℹ️ Job already exists: {report_type}")
        return None
    else:
        print(f"❌ Failed to create {report_type}: {resp.status_code}")
        print(resp.text)
        return None

def main():
    token = get_access_token()
    
    print("Creating YouTube Reporting API jobs...\n")
    
    for rt in REPORT_TYPES:
        create_job(token, rt['name'], rt['description'])
        print()
    
    print("✅ Done! Reports will be generated daily.")
    print("Note: First reports may take 24-48h to appear.")

if __name__ == '__main__':
    main()
```

Запусти:

```bash
cd ~/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 create_reporting_jobs.py
```

### 4.3 Узнать Job IDs

После создания jobs нужно узнать их ID и прописать в `weekly_report_v2.py`.

Скрипт для получения ID:

```python
#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))
from auth import get_access_token
import requests

token = get_access_token()
resp = requests.get(
    'https://youtubereporting.googleapis.com/v1/jobs',
    headers={'Authorization': f'Bearer {token}'},
    timeout=15
)

if resp.status_code == 200:
    jobs = resp.json().get('jobs', [])
    print("\n📋 Reporting Jobs:\n")
    for job in jobs:
        print(f"Name: {job['name']}")
        print(f"ID:   {job['id']}")
        print(f"Type: {job['reportTypeId']}")
        print()
else:
    print(f"❌ Error: {resp.status_code}")
```

Запусти:

```bash
python3 list_reporting_jobs.py
```

Скопируй ID каждого job и обнови в `weekly_report_v2.py`:

```python
jobs = {
    'combined': 'ТВОЙ_JOB_ID_1',
    'traffic': 'ТВОЙ_JOB_ID_2',
    'reach_ctr': 'ТВОЙ_JOB_ID_3'
}
```

---

## Шаг 5: Тестовый запуск

Теперь всё готово! Запусти скрипт вручную:

```bash
cd ~/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 weekly_report_v2.py
```

Если всё работает, увидишь:

```
Generating report for 2026-W12 (2026-03-16 to 2026-03-22)
Downloading Reporting API data...
Downloading Analytics API data...
Getting total subscriber count...
Getting details for 15 videos...
✅ Saved data for 2026-W12
```

И затем — форматированный Telegram-отчёт.

---

## Шаг 6: Настроить Cron Job

Теперь настрой автоматический еженедельный запуск.

### 6.1 Создать cron task

Используй команду OpenClaw для создания cron job:

```bash
/cron create --schedule "0 10 * * 1" --model "omniroute/cc/claude-sonnet-4-5-20250929" --prompt "Запусти скрипт ~/.openclaw/workspace/skills/yt-weekly-report/scripts/weekly_report_v2.py и отправь мне результат в Telegram" --name "youtube-weekly-report"
```

Параметры:
- `0 10 * * 1` = каждый понедельник в 10:00
- Модель: Sonnet (сложная задача, требует умного агента)
- Prompt: запускает скрипт и доставляет результат

### 6.2 Альтернатива: простой shell script

Если нужен более простой вариант (без агента):

```bash
/cron create --schedule "0 10 * * 1" --shell "cd ~/.openclaw/workspace/skills/yt-weekly-report/scripts && python3 weekly_report_v2.py | tail -n +2" --delivery telegram --name "youtube-weekly-shell"
```

Здесь:
- `tail -n +2` — убирает stderr лог (первая строка)
- `--delivery telegram` — отправляет stdout напрямую в Telegram

---

## Шаг 7: Проверить Cron

Проверь список активных cron jobs:

```bash
/cron list
```

Должен появиться `youtube-weekly-report`.

Тестовый запуск (вручную):

```bash
/cron run youtube-weekly-report
```

---

## Итого: что получилось

✅ **YouTube Data API v3** — базовая информация о видео  
✅ **YouTube Analytics API** — детальная аналитика канала  
✅ **YouTube Reporting API** — bulk отчёты с CTR  
✅ **OAuth Refresh Token** — постоянная авторизация  
✅ **Автоматический скрипт** — генерирует отчёт + сохраняет JSON  
✅ **Cron Job** — запускается каждый понедельник в 10:00  
✅ **Telegram доставка** — отчёт приходит прямо в мессенджер  

---

## Troubleshooting

### "Token file not found"

```bash
ls -la /data/.openclaw/workspace/projects/yt-analytics/token.json
```

Если файла нет — повтори Шаг 3.

### "YT_CLIENT_ID not found in .env"

```bash
cat /data/.openclaw/.env | grep YT_
```

Если пусто — повтори Шаг 2.8.

### "Analytics API failed: 403"

Проверь:
1. YouTube Analytics API включён в Google Cloud Console
2. OAuth consent screen настроен
3. Твой email добавлен в Test Users
4. Токен получен для правильного аккаунта (владелец канала)

### "No data in Reporting API"

Reporting API генерирует отчёты с задержкой 24-48 часов после создания jobs.

Проверь:

```bash
python3 list_reporting_jobs.py
```

Должны быть 3 активных jobs.

### "Job ID mismatch"

Если скрипт не находит отчёты, проверь Job IDs в `weekly_report_v2.py`:

```bash
python3 list_reporting_jobs.py
```

Скопируй правильные ID в словарь `jobs = {...}`.

---

## Документация

- [YouTube Data API v3](https://developers.google.com/youtube/v3)
- [YouTube Analytics API](https://developers.google.com/youtube/analytics)
- [YouTube Reporting API](https://developers.google.com/youtube/reporting/v1)
- [OAuth 2.0 for Desktop Apps](https://developers.google.com/identity/protocols/oauth2/native-app)
