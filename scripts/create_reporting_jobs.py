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
        print(f"✅ Created job: {job['name']}")
        print(f"   ID: {job['id']}")
        print(f"   Type: {job['reportTypeId']}")
        return job['id']
    elif resp.status_code == 409:
        print(f"ℹ️  Job already exists: {report_type}")
        return None
    else:
        print(f"❌ Failed to create {report_type}: {resp.status_code}")
        print(resp.text)
        return None

def main():
    try:
        token = get_access_token()
    except Exception as e:
        print(f"❌ Cannot get access token: {e}")
        print("\nУбедись что:")
        print("1. Файл token.json существует (запусти get_oauth_token.py)")
        print("2. YT_CLIENT_ID и YT_CLIENT_SECRET в .env")
        return 1
    
    print("Creating YouTube Reporting API jobs...\n")
    
    created_jobs = {}
    
    for rt in REPORT_TYPES:
        job_id = create_job(token, rt['name'], rt['description'])
        if job_id:
            created_jobs[rt['name']] = job_id
        print()
    
    print("✅ Done! Reports will be generated daily.")
    print("Note: First reports may take 24-48h to appear.")
    print("\nНе забудь запустить list_reporting_jobs.py чтобы получить Job IDs!")

if __name__ == '__main__':
    sys.exit(main() or 0)
