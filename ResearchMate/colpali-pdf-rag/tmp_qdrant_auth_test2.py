import requests

url = 'https://9aec0223-87ee-49c0-add4-18c3080544c4.us-east-1-1.aws.cloud.qdrant.io'
key = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.FVwRxKoOeDUGwxl7Ejf9sk8ETtAlr3d2wqma6DQckZs'
endpoints = ['/collections', '/']
headers_variants = [
    {'Api-Key': key},
    {'api-key': key},
    {'Authorization': f'Bearer {key}'},
    {'Authorization': f'ApiKey {key}'},
    {'Authorization': f'Api-Key {key}'},
    {'x-api-key': key},
]

for ep in endpoints:
    full = url.rstrip('/') + ep
    print('\n== Testing endpoint:', full)
    for h in headers_variants:
        try:
            r = requests.get(full, headers=h, timeout=10)
            print('Header:', list(h.keys())[0].ljust(12), 'Status:', r.status_code, 'Body:', r.text[:200])
        except Exception as e:
            print('Header:', list(h.keys())[0].ljust(12), 'Exception:', e)
