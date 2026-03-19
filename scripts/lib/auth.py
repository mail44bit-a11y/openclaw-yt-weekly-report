"""OAuth token management for YouTube APIs."""

import json
import os
import requests
from datetime import datetime, timedelta

TOKEN_PATH = '/data/.openclaw/workspace/projects/yt-analytics/token.json'
ENV_PATH = '/data/.openclaw/.env'

def load_env():
    """Load environment variables from .env file."""
    env = {}
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH) as f:
            for line in f:
                line = line.strip()
                if '=' in line and not line.startswith('#'):
                    key, val = line.split('=', 1)
                    env[key] = val.strip('"').strip("'")
    return env

def refresh_access_token():
    """
    Refresh OAuth access token using refresh_token.
    Returns: new access_token or raises exception.
    """
    if not os.path.exists(TOKEN_PATH):
        raise FileNotFoundError(f"Token file not found: {TOKEN_PATH}")
    
    with open(TOKEN_PATH) as f:
        token_data = json.load(f)
    
    refresh_token = token_data.get('refresh_token')
    if not refresh_token:
        raise ValueError("No refresh_token found in token.json")
    
    env = load_env()
    client_id = env.get('YT_CLIENT_ID')
    client_secret = env.get('YT_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        raise ValueError("YT_CLIENT_ID or YT_CLIENT_SECRET not found in .env")
    
    # Request new access token
    resp = requests.post('https://oauth2.googleapis.com/token', data={
        'client_id': client_id,
        'client_secret': client_secret,
        'refresh_token': refresh_token,
        'grant_type': 'refresh_token'
    }, timeout=15)
    
    if resp.status_code != 200:
        raise Exception(f"Token refresh failed: {resp.status_code} {resp.text}")
    
    new_data = resp.json()
    
    # Update token file
    token_data['access_token'] = new_data['access_token']
    token_data['expires_in'] = new_data['expires_in']
    token_data['updated_at'] = datetime.now().isoformat()
    
    with open(TOKEN_PATH, 'w') as f:
        json.dump(token_data, f, indent=2)
    
    return new_data['access_token']

def get_access_token():
    """
    Get valid access token. Refresh if expired or missing.
    Returns: access_token (str)
    """
    if not os.path.exists(TOKEN_PATH):
        raise FileNotFoundError(f"Token file not found: {TOKEN_PATH}")
    
    with open(TOKEN_PATH) as f:
        token_data = json.load(f)
    
    # Check if token is expired
    updated_at = token_data.get('updated_at')
    expires_in = token_data.get('expires_in', 3600)
    
    if updated_at:
        updated = datetime.fromisoformat(updated_at)
        expiry = updated + timedelta(seconds=expires_in)
        
        # Refresh if < 5 min remaining
        if datetime.now() >= expiry - timedelta(minutes=5):
            return refresh_access_token()
    
    # Token exists and is fresh
    access_token = token_data.get('access_token')
    if not access_token:
        return refresh_access_token()
    
    return access_token
