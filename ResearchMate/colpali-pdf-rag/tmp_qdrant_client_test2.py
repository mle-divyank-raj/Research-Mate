from qdrant_client import QdrantClient

url = 'https://9aec0223-87ee-49c0-add4-18c3080544c4.us-east-1-1.aws.cloud.qdrant.io'
key = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.FVwRxKoOeDUGwxl7Ejf9sk8ETtAlr3d2wqma6DQckZs'

variants = [
    ('api_key', {'url': url, 'api_key': key}),
    ('prefer_grpc_false', {'url': url, 'api_key': key, 'prefer_grpc': False}),
    ('port_443', {'url': url, 'api_key': key, 'port': 443, 'prefer_grpc': False}),
    ('headers_bearer', {'url': url, 'headers': {'Authorization': f'Bearer {key}'}, 'prefer_grpc': False}),
    ('http_client_params', {'url': url, 'http_client_params': {'headers': {'Authorization': f'Bearer {key}'}}, 'prefer_grpc': False}),
]

for name, kwargs in variants:
    print('\n== Variant:', name)
    try:
        client = QdrantClient(**kwargs)
        try:
            info = client.get_collections()
            print('get_collections OK: collections_count=', len(info))
        except Exception as e:
            print('get_collections failed:', type(e), e)
    except Exception as e:
        print('client init failed:', type(e), e)
