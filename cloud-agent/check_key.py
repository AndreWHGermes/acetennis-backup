import yaml
with open('/opt/data/config.yaml') as f:
    cfg = yaml.safe_load(f)
providers = cfg.get('providers', {})
for name, prov in providers.items():
    key = prov.get('api_key', '')
    if key and len(key) > 10:
        print(f'{name}: len={len(key)}, first={key[:10]}, last={key[-4:]}')
