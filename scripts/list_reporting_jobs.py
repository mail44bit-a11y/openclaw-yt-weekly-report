#!/usr/bin/env python3
"""
List YouTube Reporting API jobs and their IDs.
"""

import sys
import os

# Add lib to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

from auth import get_access_token
import requests

def main():
    try:
        token = get_access_token()
    except Exception as e:
        print(f"❌ Cannot get access token: {e}")
        return 1
    
    resp = requests.get(
        'https://youtubereporting.googleapis.com/v1/jobs',
        headers={'Authorization': f'Bearer {token}'},
        timeout=15
    )
    
    if resp.status_code == 200:
        jobs = resp.json().get('jobs', [])
        
        if not jobs:
            print("⚠️  No reporting jobs found.")
            print("Запусти create_reporting_jobs.py чтобы создать их.")
            return 1
        
        print("\n📋 Reporting Jobs:\n")
        
        job_mapping = {}
        
        for job in jobs:
            print(f"Name: {job['name']}")
            print(f"ID:   {job['id']}")
            print(f"Type: {job['reportTypeId']}")
            print()
            
            # Build mapping
            job_type = job['reportTypeId']
            if 'combined' in job_type:
                job_mapping['combined'] = job['id']
            elif 'traffic' in job_type:
                job_mapping['traffic'] = job['id']
            elif 'basic' in job_type:
                job_mapping['reach_ctr'] = job['id']
        
        if job_mapping:
            print("📝 Скопируй эти ID в weekly_report_v2.py:\n")
            print("jobs = {")
            for key, job_id in job_mapping.items():
                print(f"    '{key}': '{job_id}',")
            print("}")
            print()
        
        return 0
    else:
        print(f"❌ Error: {resp.status_code}")
        print(resp.text)
        return 1

if __name__ == '__main__':
    sys.exit(main())
