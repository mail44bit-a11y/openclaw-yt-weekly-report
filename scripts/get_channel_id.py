#!/usr/bin/env python3
"""
Get your YouTube Channel ID using YouTube Data API v3.
"""

import os
import sys
import requests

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

API_KEY = env.get('YOUTUBE_API_KEY')

if not API_KEY:
    print("❌ YOUTUBE_API_KEY не найден в /data/.openclaw/.env")
    print("\nДобавь в .env:")
    print('YOUTUBE_API_KEY="AIza...твой_ключ"')
    sys.exit(1)

print("\n🔍 Найдём твой Channel ID\n")
print("Варианты:")
print("1. Если знаешь username канала (youtube.com/@username)")
print("2. Если знаешь handle канала")
print("3. Через OAuth токен (если уже настроил)")
print()

choice = input("Выбери вариант (1/2/3): ").strip()

if choice == '1':
    username = input("\nВведи username (без @): ").strip()
    
    resp = requests.get(
        'https://www.googleapis.com/youtube/v3/channels',
        params={
            'part': 'id,snippet',
            'forUsername': username,
            'key': API_KEY
        },
        timeout=15
    )
    
    if resp.status_code != 200:
        print(f"\n❌ Ошибка API: {resp.status_code}")
        print(resp.text)
        sys.exit(1)
    
    data = resp.json()
    
    if not data.get('items'):
        print(f"\n❌ Канал с username '{username}' не найден")
        print("\nПопробуй другой вариант или найди Channel ID вручную:")
        print("YouTube Studio → Settings → Channel → Advanced settings")
        sys.exit(1)
    
    channel = data['items'][0]
    channel_id = channel['id']
    title = channel['snippet']['title']
    
    print(f"\n✅ Найден канал: {title}")
    print(f"📋 Channel ID: {channel_id}")
    print(f"\n💾 Сохрани этот ID — он понадобится для настройки skill")

elif choice == '2':
    handle = input("\nВведи handle канала (например: @username): ").strip()
    if not handle.startswith('@'):
        handle = '@' + handle
    
    # YouTube Data API v3 не поддерживает поиск по handle напрямую
    # Нужно использовать search
    resp = requests.get(
        'https://www.googleapis.com/youtube/v3/search',
        params={
            'part': 'snippet',
            'q': handle,
            'type': 'channel',
            'maxResults': 5,
            'key': API_KEY
        },
        timeout=15
    )
    
    if resp.status_code != 200:
        print(f"\n❌ Ошибка API: {resp.status_code}")
        print(resp.text)
        sys.exit(1)
    
    data = resp.json()
    
    if not data.get('items'):
        print(f"\n❌ Каналы с handle '{handle}' не найдены")
        print("\nПопробуй вариант 3 или найди Channel ID вручную:")
        print("YouTube Studio → Settings → Channel → Advanced settings")
        sys.exit(1)
    
    print(f"\n🔎 Найдено каналов: {len(data['items'])}\n")
    
    for i, item in enumerate(data['items'], 1):
        channel_id = item['snippet']['channelId']
        title = item['snippet']['title']
        description = item['snippet']['description'][:80]
        print(f"{i}. {title}")
        print(f"   ID: {channel_id}")
        print(f"   Описание: {description}...")
        print()
    
    choice_num = input("Какой из этих каналов твой? (1-5): ").strip()
    
    try:
        idx = int(choice_num) - 1
        channel_id = data['items'][idx]['snippet']['channelId']
        title = data['items'][idx]['snippet']['title']
        
        print(f"\n✅ Выбран канал: {title}")
        print(f"📋 Channel ID: {channel_id}")
        print(f"\n💾 Сохрани этот ID — он понадобится для настройки skill")
    except (ValueError, IndexError):
        print("\n❌ Неверный выбор")
        sys.exit(1)

elif choice == '3':
    print("\n📁 Загружаю Channel ID из OAuth токена...")
    
    # Попробовать загрузить из token.json
    token_path = '/data/.openclaw/workspace/projects/yt-analytics/token.json'
    
    if not os.path.exists(token_path):
        print(f"\n❌ Токен не найден: {token_path}")
        print("\nСначала запусти get_oauth_token.py чтобы получить OAuth токен")
        sys.exit(1)
    
    # Добавляем lib в path для auth module
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))
    
    from auth import get_access_token
    
    try:
        token = get_access_token()
    except Exception as e:
        print(f"\n❌ Не удалось получить access token: {e}")
        print("\nПопробуй запустить get_oauth_token.py снова")
        sys.exit(1)
    
    # Используем токен для получения списка каналов пользователя
    resp = requests.get(
        'https://www.googleapis.com/youtube/v3/channels',
        params={
            'part': 'id,snippet,statistics',
            'mine': 'true'
        },
        headers={'Authorization': f'Bearer {token}'},
        timeout=15
    )
    
    if resp.status_code != 200:
        print(f"\n❌ Ошибка API: {resp.status_code}")
        print(resp.text)
        sys.exit(1)
    
    data = resp.json()
    
    if not data.get('items'):
        print("\n❌ Каналы не найдены для этого OAuth токена")
        print("\nПроверь что авторизовался с правильного Google аккаунта")
        sys.exit(1)
    
    if len(data['items']) == 1:
        channel = data['items'][0]
        channel_id = channel['id']
        title = channel['snippet']['title']
        subs = channel['statistics'].get('subscriberCount', 'N/A')
        
        print(f"\n✅ Найден канал: {title}")
        print(f"👥 Подписчики: {subs}")
        print(f"📋 Channel ID: {channel_id}")
        print(f"\n💾 Сохрани этот ID — он понадобится для настройки skill")
    else:
        print(f"\n🔎 Найдено каналов: {len(data['items'])}\n")
        
        for i, channel in enumerate(data['items'], 1):
            channel_id = channel['id']
            title = channel['snippet']['title']
            subs = channel['statistics'].get('subscriberCount', 'N/A')
            print(f"{i}. {title} (подписчики: {subs})")
            print(f"   ID: {channel_id}\n")
        
        choice_num = input("Какой из этих каналов использовать? (1-N): ").strip()
        
        try:
            idx = int(choice_num) - 1
            channel_id = data['items'][idx]['id']
            title = data['items'][idx]['snippet']['title']
            
            print(f"\n✅ Выбран канал: {title}")
            print(f"📋 Channel ID: {channel_id}")
            print(f"\n💾 Сохрани этот ID — он понадобится для настройки skill")
        except (ValueError, IndexError):
            print("\n❌ Неверный выбор")
            sys.exit(1)

else:
    print("\n❌ Неверный выбор")
    print("\nАльтернатива: найди Channel ID вручную")
    print("YouTube Studio → Settings → Channel → Advanced settings")
    sys.exit(1)
