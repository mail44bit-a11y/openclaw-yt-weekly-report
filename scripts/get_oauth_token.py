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
    print("\nДобавь в .env:")
    print('YT_CLIENT_ID="ваш-client-id"')
    print('YT_CLIENT_SECRET="ваш-client-secret"')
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
from datetime import datetime

token_data = {
    'access_token': tokens['access_token'],
    'refresh_token': tokens['refresh_token'],
    'expires_in': tokens['expires_in'],
    'token_type': tokens['token_type'],
    'scope': tokens['scope'],
    'updated_at': datetime.now().isoformat()
}

token_path = '/data/.openclaw/workspace/projects/yt-analytics/token.json'
os.makedirs(os.path.dirname(token_path), exist_ok=True)

with open(token_path, 'w') as f:
    json.dump(token_data, f, indent=2)

print(f"\n✅ Токен сохранён: {token_path}")
print(f"🔑 Refresh token: {tokens['refresh_token'][:20]}...")
print("\nГотово! Теперь можно запускать weekly_report_v2.py")
