import json, requests, sys

with open('/opt/data/.td_key', 'r') as f:
    api_key = f.read().strip()

with open('/tmp/stairsos-analysis-prompt.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

data['model'] = 'claude-haiku-4-5-20251001'

url = 'https://token.eastai.com/v1/chat/completions'
headers = {
    'Authorization': f'Bearer {api_key}',
    'Content-Type': 'application/json'
}

payload_size = len(json.dumps(data))
print(f'Sending {payload_size} bytes...')
print(f'Model: {data["model"]}')
sys.stdout.flush()

try:
    resp = requests.post(url, json=data, headers=headers, timeout=300)
    print(f'Status: {resp.status_code}')
    sys.stdout.flush()
    
    if resp.status_code == 200:
        result = resp.json()
        content = result['choices'][0]['message']['content']
        path = '/opt/data/builder/stairsos-analysis-result.md'
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'OK - saved {len(content)} chars to {path}')
        u = result.get('usage', {})
        print(f'Tokens: in={u.get("prompt_tokens","?")}, out={u.get("completion_tokens","?")}')
    else:
        print(f'HTTP {resp.status_code}: {resp.text[:1000]}')
except requests.exceptions.Timeout:
    print('Timeout after 300s')
except Exception as e:
    print(f'Error: {e}')
