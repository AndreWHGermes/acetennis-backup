#!/usr/bin/env python3
"""Check vault for clickhouse and bormostats credentials"""
import json

with open('/opt/data/vault/keys.json') as f:
    data = json.load(f)

print("=== Looking for bormostats / clickhouse keys ===")
for k, v in data.get('keys', {}).items():
    desc = v.get('meta', {}).get('description', '')
    keywords = ['click', 'ch_', 'bormostats', 'bormo', 'mp_analytics']
    if any(kw in desc.lower() or kw in k.lower() for kw in keywords):
        print(f'{k}: {desc}')
        print(f'  value: {v.get("value", "")[:50]}...' if len(v.get('value','')) > 50 else f'  value: {v.get("value", "")}')
        print(f'  projects: {v.get("meta", {}).get("projects", [])}')
        print()

print("=== All key names ===")
for k in data.get('keys', {}):
    print(f'  {k}')
