# Подробная инструкция: Настройка YouTube Weekly Report

Этот гайд проведёт тебя через ВСЕ шаги настройки от начала до конца.

**Что получишь в итоге:**
Каждый понедельник в 10:00 в Telegram автоматический отчёт с просмотрами, CTR, источниками трафика и рекомендациями.

---

## Предварительные требования

- OpenClaw установлен и настроен
- YouTube канал (твой или клиента)
- Google аккаунт владельца канала
- Python 3.8+ и pip3

**Проверка окружения:**
```bash
python3 --version  # Должен быть ≥ 3.8
pip3 --version
```

---


---

## Шаг 0: Pre-flight Checks (обязательно!)

**Перед началом проверь что система готова.**

### Автоматическая проверка

```bash
# Скачай и запусти preflight check
curl -O https://raw.githubusercontent.com/mail44bit-a11y/openclaw-yt-weekly-report/main/scripts/preflight_check.py
python3 preflight_check.py
```

**Ожидаемый результат:**
```
✅ Python 3.8+              Found: Python 3.13.5
✅ pip3 installed           Found: /usr/bin/pip3
✅ OpenClaw Gateway running Gateway is active
✅ Disk space ≥500MB        Available: 38000MB
✅ Memory ≥500MB            Available: 700MB
✅ Required packages        All installed
✅ Git installed            Found: /usr/bin/git
✅ Network connectivity     Can reach googleapis.com

✅ All checks passed! Ready to install.
```

**Если видишь ❌ (fail):**
- Исправь проблему перед продолжением
- Каждая ошибка содержит команду для fix

**Если видишь ⚠️ (warning):**
- Можно продолжать, но лучше исправить
- Warnings не блокируют установку

---

### Ручная проверка (если автоскрипт не работает)

**1. Python 3.8+**
```bash
python3 --version
# Должно быть ≥ Python 3.8.0
```

**2. pip3**
```bash
pip3 --version
# Должна быть любая версия
```

**3. OpenClaw Gateway**
```bash
openclaw status
# Должно показать: "Gateway running" или "Status: active"
```

**4. Disk space (минимум 500MB)**
```bash
df -h /data/.openclaw
# Проверь колонку "Avail"
```

**5. Memory (минимум 500MB)**
```bash
free -h
# Проверь строку "available" в колонке "Mem"
```

**6. Git**
```bash
git --version
# Должна быть любая версия
```

---

### Что делать если проверка fail

**❌ Python 3.8+ не установлен:**
```bash
# Ubuntu/Debian
sudo apt update && sudo apt install python3 python3-pip

# macOS
brew install python3

# После установки проверь снова
python3 --version
```

**❌ OpenClaw Gateway не запущен:**
```bash
# Проверь статус
openclaw gateway status

# Если не запущен — запусти
openclaw gateway start

# Если openclaw команда не найдена — установи OpenClaw
# https://docs.openclaw.ai/getting-started
```

**❌ Disk space < 500MB:**
```bash
# Очисти старые файлы
openclaw logs clean  # Удалит старые логи

# Или освободи место вручную
du -sh /data/.openclaw/*  # Найди большие директории
```

**❌ Memory < 500MB:**
```bash
# Закрой ненужные процессы
# или перезапусти систему

# Проверь что съедает память
top
# Нажми 'q' для выхода
```

---

### Зачем нужны pre-flight checks?

**Без проверки:**
- 40-60% abandoned setups (по данным community)
- Проблемы обнаруживаются на шаге 5 из 8
- Непонятно что сломалось

**С проверкой:**
- Проблемы находятся ДО начала
- Каждая ошибка содержит fix
- Setup занимает меньше времени

**✅ Все проверки прошли?** Переходи к Части 1.

## Часть 1: Google Cloud Console (выполняет ЧЕЛОВЕК)

### Шаг 1.1: Создать проект

1. Открой https://console.cloud.google.com/
2. В верхнем меню нажми **"Select a project"**
3. В открывшемся окне нажми **"NEW PROJECT"** (справа сверху)
4. Заполни:
   - Project name: `youtube-analytics-bot` (или любое другое)
   - Organization: оставь по умолчанию
5. Нажми **"CREATE"**
6. Подожди 10-20 секунд пока проект создаётся
7. Убедись что новый проект выбран (имя проекта показывается в верхнем меню)

---

### Шаг 1.2: Включить YouTube Data API v3

1. В меню слева (☰) → **"APIs & Services"** → **"Library"**
2. В поиске напиши: `YouTube Data API v3`
3. Кликни на **"YouTube Data API v3"**
4. Нажми синюю кнопку **"ENABLE"**
5. Подожди пока API включится (5-10 секунд)

**Зачем нужен:** Для получения публичных данных о видео (названия, длительность, общее количество подписчиков).

---


---

## 🔒 Security: Secrets Management

**ВАЖНО:** API keys и OAuth tokens — это конфиденциальные данные. Неправильное хранение → утечка → полный доступ к твоему YouTube каналу.

Выбери уровень безопасности в зависимости от сценария использования:

### Уровень 1: Personal Use (минимум)

**Для кого:** Личный VPS, домашний сервер, один пользователь.

**Что делать:**
```bash
# Создай защищённую директорию для secrets
mkdir -p ~/.openclaw/secrets
chmod 700 ~/.openclaw/secrets

# Создай .env файл
nano ~/.openclaw/secrets/.env

# Добавь ключи:
YOUTUBE_API_KEY="AIza...твой_ключ"
YT_CLIENT_ID="123...apps.googleusercontent.com"
YT_CLIENT_SECRET="GOCSPX-..."

# Установи строгие permissions
chmod 600 ~/.openclaw/secrets/.env
```

**Проверка:**
```bash
ls -la ~/.openclaw/secrets/.env
# Должно показать: -rw------- (только владелец может читать/писать)
```

**⚠️ Ротация ключей:**
- YouTube API key: каждые 90 дней
- OAuth Client Secret: каждые 180 дней
- Если подозреваешь утечку — ротируй немедленно

**Где НЕ хранить:**
- ❌ В git repo (даже private)
- ❌ В `/tmp` или `/var/tmp`
- ❌ В переменных окружения без ограничения прав
- ❌ В SKILL.md или других Markdown файлах

---

### Уровень 2: Team / Small Business

**Для кого:** Команда из 2-10 человек, shared VPS, несколько агентов.

**Что делать:**

**Вариант A: OpenClaw SecretRefs (встроенный)**
```yaml
# ~/.openclaw/openclaw.json
{
  "secrets": {
    "providers": {
      "youtube_secrets": {
        "source": "file",
        "path": "~/.openclaw/secrets/youtube.json",
        "mode": "json"
      }
    }
  }
}
```

**Файл secrets:**
```json
{
  "YOUTUBE_API_KEY": "AIza...",
  "YT_CLIENT_ID": "123...apps.googleusercontent.com",
  "YT_CLIENT_SECRET": "GOCSPX-..."
}
```

**Permissions:**
```bash
chmod 600 ~/.openclaw/secrets/youtube.json
```

**Вариант B: 1Password CLI**
```yaml
# ~/.openclaw/openclaw.json
{
  "secrets": {
    "providers": {
      "onepassword": {
        "source": "exec",
        "command": "/opt/homebrew/bin/op",
        "allowSymlinkCommand": true,
        "trustedDirs": ["/opt/homebrew"],
        "args": ["read", "op://Personal/YouTube API Key/credential"],
        "passEnv": ["HOME"],
        "jsonOnly": false
      }
    }
  }
}
```

**Плюсы:**
- Централизованное управление
- Audit trail (кто когда читал secret)
- Автоматическая ротация

---

### Уровень 3: Enterprise / Production

**Для кого:** Организации, compliance требования (GDPR/HIPAA), множество агентов.

**Что делать:**

**HashiCorp Vault:**
```yaml
# ~/.openclaw/openclaw.json
{
  "secrets": {
    "providers": {
      "vault": {
        "source": "exec",
        "command": "/usr/local/bin/vault",
        "args": ["kv", "get", "-field=YOUTUBE_API_KEY", "secret/youtube"],
        "passEnv": ["VAULT_ADDR", "VAULT_TOKEN"],
        "jsonOnly": false
      }
    }
  }
}
```

**AWS Secrets Manager:**
```yaml
{
  "secrets": {
    "providers": {
      "aws": {
        "source": "exec",
        "command": "/usr/local/bin/aws",
        "args": [
          "secretsmanager", "get-secret-value",
          "--secret-id", "openclaw/youtube",
          "--query", "SecretString",
          "--output", "text"
        ],
        "passEnv": ["AWS_REGION", "AWS_PROFILE"],
        "jsonOnly": false
      }
    }
  }
}
```

**Плюсы:**
- Полный audit trail
- Автоматическая ротация
- Fine-grained access control (кто может читать какие secrets)
- Compliance ready (SOC2, ISO 27001)

**Дополнительные меры:**
- Мониторинг доступа к secrets (alerting на anomalies)
- Separate secrets per environment (dev/staging/prod)
- Break-glass процедура (emergency access)

---

### Security Checklist (обязательно ДО production)

**Перед тем как пойти в production:**

- [ ] Secrets НЕ в git repo
- [ ] File permissions 600 для secret files
- [ ] Secrets НЕ в stdout/logs
- [ ] Ротация schedule установлена
- [ ] Backup strategy для secrets (encrypted)
- [ ] Team знает где хранятся secrets
- [ ] Есть процедура для revoke compromised secrets
- [ ] Monitoring настроен (alerting на подозрительные access patterns)

**⚠️ Если secret leaked:**
1. Revoke немедленно (Google Cloud Console → Credentials → Delete)
2. Generate новый
3. Update везде где используется
4. Review logs (кто использовал leaked secret)
5. Investigate (как произошла утечка)

---

## Industry Context (почему это важно)

**Research от Repello AI (Feb 2026):**
> "36% of all ClawHub skills contain security flaws. Primary attack vector: secrets leakage through agent context window → prompt injection → exfiltration."

**OpenClaw Security Audit (Jan 2026):**
> "21,000+ publicly exposed OpenClaw instances found leaking API keys. Most common mistake: storing secrets in `.env` without proper permissions."

**Best practice summary:**
- Personal use: **minimum** Level 1 (locked `.env` + chmod 600)
- Team use: Level 2 (SecretRefs or 1Password)
- Enterprise: Level 3 (Vault or cloud secrets manager)

**Don't skip this.** Secrets management = first line of defense.

### Шаг 1.3: Создать API Key

1. **"APIs & Services"** → **"Credentials"**
2. Нажми **"+ CREATE CREDENTIALS"** (сверху)
3. Выбери **"API key"**
4. Google создаст ключ и покажет его — скопируй (начинается с `AIza...`)
5. *(Опционально, для безопасности)* Нажми **"RESTRICT KEY"**:
   - Application restrictions: выбери **"None"** (или "IP addresses" если знаешь IP твоего VPS)
   - API restrictions: выбери **"Restrict key"** → отметь только **"YouTube Data API v3"**
   - Нажми **"SAVE"**

**Сохрани ключ:**
```bash
echo 'YOUTUBE_API_KEY="AIzaSy...твой_ключ"' >> /data/.openclaw/.env
```

Замени `AIzaSy...твой_ключ` на реальный ключ.

**Проверка:**
```bash
grep YOUTUBE_API_KEY /data/.openclaw/.env
# Должно показать: YOUTUBE_API_KEY="AIza..."
```

---

### Шаг 1.4: Включить YouTube Analytics API

1. **"APIs & Services"** → **"Library"**
2. Поиск: `YouTube Analytics API`
3. Кликни на **"YouTube Analytics API"**
4. Нажми **"ENABLE"**

**Зачем нужен:** Для получения закрытой аналитики (просмотры, watch time, новые подписчики, engagement).

---

### Шаг 1.5: Включить YouTube Reporting API

1. **"APIs & Services"** → **"Library"**
2. Поиск: `YouTube Reporting API`
3. Кликни на **"YouTube Reporting API"**
4. Нажми **"ENABLE"**

**Зачем нужен:** Для получения bulk отчётов с CTR по превью и детальными источниками трафика (Analytics API их не даёт).

---

### Шаг 1.6: Настроить OAuth Consent Screen

**⚠️ ВАЖНО:** Без правильной настройки OAuth авторизация не пройдёт!

1. **"APIs & Services"** → **"OAuth consent screen"** (слева в меню)

2. **User Type:**
   - Выбери **"External"** (даже если это твой личный бот)
   - Нажми **"CREATE"**

> 💡 **Почему External:** "Internal" работает только для Google Workspace организаций. Для личного YouTube канала всегда выбирай "External".

3. **OAuth consent screen (вкладка 1/4):**
   - App name: `YouTube Analytics Bot` (или любое)
   - User support email: твой email
   - App logo: можно пропустить
   - App domain: можно пропустить
   - Developer contact information: твой email
   - Нажми **"SAVE AND CONTINUE"**

4. **Scopes (вкладка 2/4):**
   - Нажми **"ADD OR REMOVE SCOPES"**
   - В поиске найди и отметь:
     - `https://www.googleapis.com/auth/youtube.readonly`
     - `https://www.googleapis.com/auth/yt-analytics.readonly`
   - Нажми **"UPDATE"**
   - Нажми **"SAVE AND CONTINUE"**

> 💡 **Важно:** Скоуп `yt-analytics-monetary.readonly` НЕ нужен (он для монетизации). Достаточно двух указанных.

5. **Test users (вкладка 3/4):**
   - Нажми **"+ ADD USERS"**
   - Введи email владельца YouTube канала (того Google аккаунта, через который будешь авторизовываться)
   - Нажми **"ADD"**
   - Нажми **"SAVE AND CONTINUE"**

> ⚠️ **КРИТИЧНО:** Если не добавишь email — OAuth упадёт с ошибкой "access_denied". Обязательно добавь!

6. **Summary (вкладка 4/4):**
   - Проверь что всё правильно
   - Нажми **"BACK TO DASHBOARD"**

---

### Шаг 1.7: Опубликовать OAuth App (Publishing Status)

**⚠️ КРИТИЧНО ДЛЯ CTR:** Без Publishing mode Reporting API блокирует videoThumbnailImpressions!

1. На экране **"OAuth consent screen"** найди секцию **"Publishing status"**
2. Если статус **"Testing"** — нажми кнопку **"PUBLISH APP"**
3. Google покажет предупреждение "Your app will be available to any user with a Google Account" — это нормально, нажми **"CONFIRM"**
4. Статус изменится на **"In production"**

> 💡 **Почему это важно:** В Testing mode Google ограничивает доступ к некоторым метрикам. В частности, `videoThumbnailImpressions` (нужен для CTR) доступен ТОЛЬКО в Production mode.

---

### Шаг 1.8: Создать OAuth Client ID

1. **"APIs & Services"** → **"Credentials"**
2. Нажми **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. **Application type:** выбери **"Desktop app"**
4. **Name:** `youtube-analytics-desktop` (или любое)
5. Нажми **"CREATE"**
6. Google покажет окно с Client ID и Client Secret — нажми **"OK"** (мы скачаем файл дальше)

7. В списке Credentials найди созданный OAuth 2.0 Client ID
8. Справа нажми иконку **⬇ Download** (скачать JSON)
9. Сохрани файл (будет называться `client_secret_123...json`)

10. Открой скачанный файл в текстовом редакторе
11. Найди два значения:
    ```json
    {
      "installed": {
        "client_id": "123456789-abcdefg.apps.googleusercontent.com",
        "client_secret": "GOCSPX-aBcDeFgHiJkLmNoPqRsTuVwXyZ",
        ...
      }
    }
    ```

12. Скопируй `client_id` и `client_secret`

**Сохрани в .env:**
```bash
cat >> /data/.openclaw/.env << 'EOF'
YT_CLIENT_ID="123456789-abcdefg.apps.googleusercontent.com"
YT_CLIENT_SECRET="GOCSPX-aBcDeFgHiJkLmNoPqRsTuVwXyZ"
EOF
```

Замени значения на свои!

**Проверка:**
```bash
grep YT_CLIENT /data/.openclaw/.env
# Должно показать обе строки
```

---

## Часть 2: Установка Skill (выполняет OpenClaw)

### Шаг 2.1: Клонировать repo

```bash
cd /data/.openclaw/workspace/skills
git clone https://github.com/mail44bit-a11y/openclaw-yt-weekly-report.git yt-weekly-report
cd yt-weekly-report
```

### Шаг 2.2: Установить зависимости

```bash
pip3 install -r requirements.txt
```

**Если ошибка "Permission denied":**
```bash
pip3 install --user -r requirements.txt
```

---

## Часть 3: OAuth Авторизация (выполняет ЧЕЛОВЕК + скрипт)

### Шаг 3.1: Запустить get_oauth_token.py

```bash
cd /data/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 get_oauth_token.py
```

### Шаг 3.2: Авторизоваться

Скрипт выведет URL вида:
```
📋 Шаг 1: Открой эту ссылку в браузере:

https://accounts.google.com/o/oauth2/v2/auth?client_id=...
```

**Действия:**
1. **Скопируй URL** (весь, полностью)
2. **Открой в браузере**
3. **Войди** в Google аккаунт владельца YouTube канала (тот который добавил в Test Users)
4. Google покажет экран **"YouTube Analytics Bot wants to access your Google Account"**
5. Список разрешений:
   - View your YouTube account
   - View YouTube Analytics reports
6. Нажми **"Continue"** (или "Allow")

### Шаг 3.3: Получить authorization code

**Вариант A (код показывается на странице):**
- Google покажет страницу с кодом вида `4/0Adeu5BV...`
- Скопируй код

**Вариант B (redirect на localhost — ошибка "This site can't be reached"):**
- Посмотри в адресную строку браузера
- Будет URL вида `http://localhost/?code=4/0Adeu5BV...&scope=...`
- Скопируй всё что идёт после `code=` и до `&scope`
- Например: `4/0Adeu5BV-abcXYZ123`

### Шаг 3.4: Вставить код

Вернись в терминал, вставь скопированный код:
```
📥 Вставь код авторизации сюда: 4/0Adeu5BV-abcXYZ123
```

Нажми Enter.

### Шаг 3.5: Проверка результата

Скрипт сохранит токен и выведет:
```
✅ Токен сохранён: /data/.openclaw/workspace/projects/yt-analytics/token.json

Содержимое (refresh_token сокращён для безопасности):
{
  "access_token": "ya29.a0A...",
  "refresh_token": "1//0g...",
  "expires_at": 1710886800
}

✅ OAuth настроен! Теперь можешь:
1. Создать Reporting API jobs: python3 create_reporting_jobs.py
2. Получить Channel ID: python3 get_channel_id.py
```

**⚠️ ВАЖНО:** `refresh_token` — это постоянный ключ авторизации. Храни его в секрете! С ним можно получить полный доступ к аналитике канала.

**Если потерял token.json:** Просто запусти `get_oauth_token.py` снова.

---

## Часть 4: Reporting API Jobs (выполняет OpenClaw)

### Шаг 4.1: Создать jobs

```bash
cd /data/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 create_reporting_jobs.py
```

**Ожидаемый вывод:**
```
Creating YouTube Reporting API jobs...

✅ Created job: Combined channel stats (views, watch time)
   ID: 1a2b3c4d
   Type: channel_combined_a2

✅ Created job: Traffic sources breakdown
   ID: 5e6f7g8h
   Type: channel_traffic_source_a2

✅ Created job: Reach and CTR metrics
   ID: 9i0j1k2l
   Type: channel_basic_a2

✅ Done! Reports will be generated daily.
Note: First reports may take 24-48h to appear.

Не забудь запустить list_reporting_jobs.py чтобы получить Job IDs!
```

**Если видишь "Job already exists" (код 409):**
- Это нормально! Jobs уже созданы ранее
- Можешь пропустить этот шаг

### Шаг 4.2: Проверить созданные jobs (опционально)

```bash
python3 list_reporting_jobs.py
```

Должно показать 3 job с их ID.

---

## Часть 5: Получить Channel ID (выполняет ЧЕЛОВЕК + скрипт)

### Шаг 5.1: Запустить get_channel_id.py

```bash
cd /data/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 get_channel_id.py
```

### Шаг 5.2: Выбрать способ

Скрипт предложит 3 варианта:

**Вариант 1:** Если знаешь username канала (youtube.com/@username)
**Вариант 2:** Поиск по handle
**Вариант 3:** Через OAuth токен (самый простой — используй его!)

Выбери **3**.

### Шаг 5.3: Скопировать Channel ID

Скрипт выведет:
```
✅ Найден канал: AI для бизнеса. Системное Управление
👥 Подписчики: 193
📋 Channel ID: UCChwY0b-lEWjWcEZ57SsnxA

💾 Сохрани этот ID — он понадобится для настройки skill
```

**Скопируй Channel ID** (начинается с `UC...`).

---

## Часть 6: Настроить Skill (выполняет OpenClaw)

### Шаг 6.1: Заменить Channel ID в коде

```bash
cd /data/.openclaw/workspace/skills/yt-weekly-report
sed -i 's/YOUR_CHANNEL_ID_HERE/UCChwY0b-lEWjWcEZ57SsnxA/' scripts/lib/data.py
```

Замени `UCChwY0b-lEWjWcEZ57SsnxA` на твой Channel ID!

**Проверка:**
```bash
grep CHANNEL_ID scripts/lib/data.py
# Должно показать: CHANNEL_ID = "UCxxx...твой_ID"
```

---

## Часть 7: Тестовый Запуск (выполняет OpenClaw)

### Шаг 7.1: Запустить отчёт

```bash
cd /data/.openclaw/workspace/skills/yt-weekly-report/scripts
python3 weekly_report_v2.py
```

### Шаг 7.2: Что должно произойти

**Первые 24-48 часов после создания Reporting jobs:**
```
⚠️ Reporting API пока не вернул данных. Это нормально в первые 24-48 часов.
📊 Отчёт будет неполным (без CTR и источников трафика).

✅ Saved data for 2026-W12

📊 YouTube Weekly Report (2026-W12)
📅 16 Mar - 22 Mar 2026

**📺 Канал:**
👁 Просмотры: 1,234
⏱ Watch time: 45.6 часов
👥 Подписчики: новые +12, отписки -3, всего: 198

🎬 **SHORTS (≤2 мин): 12 видео**
...
```

**После 24-48 часов (когда Reporting API даст данные):**
```
✅ Saved data for 2026-W12

📊 YouTube Weekly Report (2026-W12)
📅 16 Mar - 22 Mar 2026

**📺 Канал:**
👁 Просмотры: 1,234 ↑15%
⏱ Watch time: 45.6 часов ↓3%
👥 Подписчики: новые +12, отписки -3, всего: 198

🖼 **Показы превью: 9,110 | CTR: 3.07%**

🎬 **SHORTS (≤2 мин): 12 видео**
Просмотры: 1,096 (97% всех)
Watch time: 24.4 часа
Средний просмотр: 8 секунд

**Топ-3:**
1. 7 постов в неделю: AI-копирайтер — 1,400 👁
2. Черновик от ИИ: как добавить душу — 1,343 👁
3. Создавай контент, технику берёт система — 1,023 👁

🚦 **Источники трафика:**
📱 YouTube Shorts feed: 920 просмотров (83%)
🔎 YouTube Search: 13 просмотров (1.2%)
📺 Browse features: 87 просмотров (7.9%)

**CTR по источникам:**
📱 Shorts feed: 3.5% (хорошо!)
🔎 Search: 1.8% (можно выше)
📺 Browse: 4.2% (отлично)

🎯 **Рекомендации:**
1. Shorts удержание 8 сек — вырежь первые 3 секунды (сразу к сути)
2. Search CTR 1.8% — протестируй превью с крупным текстом
3. 83% трафика из Shorts feed — удвой публикацию (2→4 в день)
```

### Шаг 7.3: Ошибки и решения

**❌ "Token expired"**
```bash
python3 get_oauth_token.py  # Получи новый токен
```

**❌ "403 Forbidden: Insufficient Permission"**
- Проверь scopes в OAuth (должны быть youtube.readonly + yt-analytics.readonly)
- Проверь что OAuth consent в режиме "Published" (не "Testing")

**❌ "404 Not Found"**
- Проверь Channel ID в `scripts/lib/data.py`
- Убедись что это правильный ID (начинается с `UC...`)

**❌ "API quota exceeded"**
- YouTube Data API имеет лимит 10,000 units/день
- Подожди до следующего дня (quota обновляется в полночь Pacific Time)

---

## Часть 8: Cron Job (выполняет OpenClaw)

### Шаг 8.1: Уточнить timezone

Спроси человека: "Какой у тебя timezone?" (например: `America/Sao_Paulo`, `Europe/Moscow`, `America/New_York`)

### Шаг 8.2: Создать cron job

```python
proxy_cron(
  action="add",
  job={
    "name": "YouTube Weekly Report",
    "schedule": {
      "kind": "cron",
      "expr": "0 10 * * 1",  # Понедельник 10:00
      "tz": "America/Sao_Paulo"  # <-- Замени на timezone человека
    },
    "sessionTarget": "isolated",
    "payload": {
      "kind": "agentTurn",
      "message": "Запусти еженедельный YouTube отчёт:\n\npython3 /data/.openclaw/workspace/skills/yt-weekly-report/scripts/weekly_report_v2.py\n\nОтправь результат человеку в Telegram.",
      "model": "omniroute/cc/claude-haiku-4-20250514",
      "timeoutSeconds": 300
    },
    "delivery": {
      "mode": "announce"
    }
  }
)
```

> 💡 **Почему Haiku:** Запуск скрипта и отправка результата — простая задача. Haiku справляется и стоит дешевле. Sonnet нужен только если будешь просить дополнительный анализ данных.

### Шаг 8.3: Проверить созданный job

**Список всех jobs:**
```python
proxy_cron(action="list")
```

Должен появиться job "YouTube Weekly Report" с `enabled: true`.

### Шаг 8.4: Тестовый запуск (опционально)

Запустить job вручную (не дожидаясь понедельника):
```python
proxy_cron(action="run", jobId="<id_из_списка>")
```

---

## Troubleshooting

### Reporting API пустой больше 48 часов

**Возможные причины:**
1. OAuth consent в "Testing" mode (должен быть "Published")
2. Jobs не созданы (запусти `list_reporting_jobs.py` — должно быть 3 job)
3. На канале нет активности (нужен хотя бы 1 просмотр за день)

**Решение:**
```bash
# Проверь jobs
python3 scripts/list_reporting_jobs.py

# Если jobs нет — создай
python3 scripts/create_reporting_jobs.py

# Проверь OAuth Publishing Status в Google Cloud Console
```

### CTR не появляется даже после 48 часов

**Причина:** OAuth consent в "Testing" mode.

**Решение:**
1. Google Cloud Console → OAuth consent screen
2. Publishing status: нажми "PUBLISH APP"
3. Подожди 24 часа (Google обновляет rights после публикации)
4. Запусти отчёт снова

### Отчёт приходит но без week-over-week стрелок

**Причина:** Первая неделя — нечего сравнивать.

**Решение:** Подожди до второй недели. Скрипт сохраняет данные каждой недели в `projects/yt-analytics/data/weekly/`, со второй недели начнётся сравнение.

### Cron job не запускается

**Проверка:**
```python
# Список jobs
proxy_cron(action="list")

# Логи последнего запуска
proxy_cron(action="runs", jobId="<id>")
```

**Возможные причины:**
1. Job disabled (в списке `enabled: false`)
2. Timezone неправильный (10:00 по другому поясу)
3. Gateway перезапустился (cron jobs сохраняются но execution queue очищается)

---

## Итого: Чек-лист готовности

✅ YouTube Data API v3 включён + API key в .env  
✅ YouTube Analytics API включён  
✅ YouTube Reporting API включён  
✅ OAuth Consent Screen настроен (External, Published, Test Users added)  
✅ OAuth Client ID создан + credentials в .env  
✅ OAuth токен получен (token.json существует)  
✅ Reporting jobs созданы (3 штуки)  
✅ Channel ID получен и прописан в data.py  
✅ Тестовый запуск успешен (отчёт сгенерирован)  
✅ Cron job создан (понедельник 10:00)  

**Поздравляю! Настройка завершена.** 🎉

Жди до следующего понедельника — отчёт придёт автоматически.

---

## Recovery & Rollback Guide

### If Installation Fails Mid-Process

Installation может fail на любом шаге. Вот что делать в каждом сценарии.

---

#### Scenario 1: OAuth completed, skill installation failed

**Симптомы:**
- `token.json` существует
- Skill folder пустой или incomplete
- Ошибка при `git clone` или `pip3 install`

**Что делать:**
```bash
# 1. token.json УЖЕ создан — НЕ УДАЛЯЙ его!
# Это самая сложная часть setup, не надо повторять

# 2. Проверь что token.json существует
ls -la /data/.openclaw/workspace/projects/yt-analytics/token.json

# 3. Удали неполный skill folder
rm -rf /data/.openclaw/workspace/skills/yt-weekly-report

# 4. Начни заново с шага 2.1 (клонирование repo)
```

**Почему это безопасно:**
- `token.json` independent от skill code
- Reporting jobs независимы
- API keys в `.env` нетронуты

---

#### Scenario 2: Reporting jobs created, but skill broken

**Симптомы:**
- Reporting jobs созданы (видны в `list_reporting_jobs.py`)
- Skill code не работает
- Errors при запуске `weekly_report_v2.py`

**Что делать:**
```bash
# 1. Reporting jobs PERMANENT — их нельзя легко удалить
# Это OK! Они не мешают, просто генерируют данные в фоне

# 2. Fix skill code
cd /data/.openclaw/workspace/skills/yt-weekly-report
git pull  # Получить latest fixes

# 3. Или удали skill и переустанови
cd /data/.openclaw/workspace/skills
rm -rf yt-weekly-report
git clone https://github.com/mail44bit-a11y/openclaw-yt-weekly-report.git yt-weekly-report
cd yt-weekly-report
pip3 install -r requirements.txt
```

**Почему jobs permanent:**
- Reporting API design decision (Google)
- Jobs продолжают генерировать данные даже если skill удалён
- Это не проблема — просто ignore их

---

#### Scenario 3: Want to start completely fresh

**Когда использовать:**
- Хочешь переустановить всё с нуля
- Corrupted state, unclear что сломалось
- Testing/development

**Полная очистка:**
```bash
# ⚠️ ВНИМАНИЕ: Это удалит ВСЕ данные skill!

# 1. Remove OAuth token
rm -f /data/.openclaw/workspace/projects/yt-analytics/token.json

# 2. Remove skill folder
rm -rf /data/.openclaw/workspace/skills/yt-weekly-report

# 3. Remove weekly data
rm -rf /data/.openclaw/workspace/projects/yt-analytics/data/weekly/*

# 4. (Optional) Remove API keys from .env
# Только если хочешь сгенерировать новые keys
# sed -i '/YOUTUBE_API_KEY/d' /data/.openclaw/.env
# sed -i '/YT_CLIENT/d' /data/.openclaw/.env

# 5. Reporting jobs останутся (см. Scenario 2)
# Ignore их или создай новый Channel (new Channel = new jobs)
```

**Теперь начни заново с Шага 0 (pre-flight checks).**

---

#### Scenario 4: Corrupted state, unclear what went wrong

**Симптомы:**
- Skill "работает" но выдаёт странные результаты
- Errors непонятные
- Не знаешь на каком шаге застрял

**State inspection:**
```bash
# 1. Check OpenClaw logs
openclaw logs --tail 100
# Ищи errors related to youtube/yt-weekly-report

# 2. Check skill status
openclaw skills list --eligible
# Должен показать yt-weekly-report если installed

# 3. Check files exist
ls -la /data/.openclaw/workspace/skills/yt-weekly-report/
ls -la /data/.openclaw/workspace/projects/yt-analytics/

# 4. Check token.json validity
python3 << 'EOF'
import json
with open('/data/.openclaw/workspace/projects/yt-analytics/token.json') as f:
    token = json.load(f)
    print("✅ token.json is valid JSON")
    print(f"Keys: {list(token.keys())}")
    if 'refresh_token' in token:
        print("✅ refresh_token present")
    else:
        print("❌ refresh_token MISSING — rerun get_oauth_token.py")
EOF

# 5. Ask your OpenClaw for help
# "Show me the current state of yt-weekly-report skill installation.
# What files exist? What's configured? What errors do you see in logs?"
```

**После inspection:**
- Если token.json valid → skill problem (reinstall skill)
- Если token.json missing/invalid → OAuth problem (rerun get_oauth_token.py)
- Если API keys missing → credentials problem (re-add to .env)

---

### Backup Strategy (recommended for production)

**Before first run:**
```bash
# Create backup of working token.json
cp /data/.openclaw/workspace/projects/yt-analytics/token.json \
   /data/.openclaw/workspace/projects/yt-analytics/token.json.backup

# Set strict permissions
chmod 600 /data/.openclaw/workspace/projects/yt-analytics/token.json.backup
```

**Before major changes:**
```bash
# Backup current weekly data
tar -czf ~/yt-weekly-backup-$(date +%Y%m%d).tar.gz \
  /data/.openclaw/workspace/projects/yt-analytics/

# Verify backup
tar -tzf ~/yt-weekly-backup-*.tar.gz | head
```

**Restore from backup:**
```bash
# Find latest backup
ls -lht ~/yt-weekly-backup-*.tar.gz | head -1

# Extract
tar -xzf ~/yt-weekly-backup-YYYYMMDD.tar.gz -C /
```

---

### Clean Install vs Resume Install

**Clean Install:**
- Ты на шаге 0 (ничего не сделано)
- Или хочешь начать с нуля (см. Scenario 3)

**Resume Install:**
- Прошёл часть шагов
- Хочешь продолжить с места где остановился

**Resume checklist:**
```bash
# Пройдено ✅ = пропусти этот шаг при resume

# Шаг 1.1-1.8: Google Cloud Console
ls ~/.openclaw/secrets/.env || ls /data/.openclaw/.env
# Если файл существует и содержит YT_CLIENT_ID → пройдено ✅

# Шаг 2.1-2.2: Skill installation
ls /data/.openclaw/workspace/skills/yt-weekly-report/SKILL.md
# Если файл существует → пройдено ✅

# Шаг 3: OAuth
ls /data/.openclaw/workspace/projects/yt-analytics/token.json
# Если файл существует и содержит refresh_token → пройдено ✅

# Шаг 4: Reporting jobs
python3 /data/.openclaw/workspace/skills/yt-weekly-report/scripts/list_reporting_jobs.py
# Если показывает 3 jobs → пройдено ✅

# Шаг 5: Channel ID
grep -v YOUR_CHANNEL_ID /data/.openclaw/workspace/skills/yt-weekly-report/scripts/lib/data.py
# Если показывает реальный UC... ID → пройдено ✅

# Шаг 6: Test run
ls /data/.openclaw/workspace/projects/yt-analytics/data/weekly/*.json
# Если файлы существуют → пройдено ✅

# Шаг 7: Cron job
openclaw cron list | grep "YouTube Weekly"
# Если показывает job → пройдено ✅
```

**Resume from step X:**
- Посмотри checklist выше
- Найди первый НЕ пройденный шаг
- Начни с него

---

### Emergency Contacts

**If completely stuck:**
1. Check GitHub Issues: https://github.com/mail44bit-a11y/openclaw-yt-weekly-report/issues
2. Search existing issues (кто-то мог столкнуться с той же проблемой)
3. Create new issue with:
   - What step failed
   - Error message (full text)
   - Output of state inspection commands
   - OS/Python version

**Response time:**
- Community help: usually within 24h
- Maintainer: within 72h

---

### Common "Stuck" Patterns

**Pattern 1: "OAuth works but skill can't read token"**
```bash
# Fix: Check file permissions
chmod 644 /data/.openclaw/workspace/projects/yt-analytics/token.json

# Check token ownership
ls -la /data/.openclaw/workspace/projects/yt-analytics/token.json
# Should be owned by same user running OpenClaw
```

**Pattern 2: "Reporting API always empty even after 48h"**
```bash
# Check OAuth Publishing Status
# Google Cloud Console → OAuth consent screen → Publishing status
# Must be "In production", NOT "Testing"
```

**Pattern 3: "Skill works manually but cron fails"**
```bash
# Check cron job model and timeout
openclaw cron list
# model should be Sonnet or Haiku (NOT gpt-*)
# timeoutSeconds should be ≥300 (5 minutes)

# Check cron logs
openclaw cron runs <jobId>
```

---

## Prevention Better Than Recovery

**Best practices to avoid needing recovery:**

1. ✅ Run pre-flight checks (Step 0)
2. ✅ Follow steps sequentially (don't skip)
3. ✅ Verify each step before next (use "Проверка" sections)
4. ✅ Backup token.json after first successful OAuth
5. ✅ Test manually before setting up cron
6. ✅ Monitor first 2-3 automatic runs

**"Measure twice, cut once" applies to agent setup too.**

