from qdrant_client import QdrantClient

url = 'https://9aec0223-87ee-49c0-add4-18c3080544c4.us-east-1-1.aws.cloud.qdrant.io'
key = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.FVwRxKoUeDUGwxl7Ejf9sk8ETtAlr3d2wqma6DQckZs'

variants = [
    {'name': 'default', 'kwargs': {'url': url, 'api_key': key}},
    {'name': 'prefer_grpc_false', 'kwargs': {'url': url, 'api_key': key, 'prefer_grpc': False}},
    {'name': 'port_443', 'kwargs': {'url': url, 'api_key': key, 'port': 443}},
    {'name': 'prefer_grpc_false_port_443', 'kwargs': {'url': url, 'api_key': key, 'prefer_grpc': False, 'port': 443}},
]

for v in variants:
    print('\n== Variant:', v['name'])
    try:
        client = QdrantClient(**v['kwargs'])
        try:
            info = client.get_collections()
            print('get_collections OK:', info)
        except Exception as e:
            print('get_collections failed:', type(e), e)
        try:
            ver = client.get_version()
            print('get_version OK:', ver)
        except Exception as e:
            print('get_version failed:', type(e), e)
    except Exception as e:
        print('client init failed:', type(e), e)
