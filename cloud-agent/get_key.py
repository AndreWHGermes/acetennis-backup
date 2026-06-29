
import re
with open('/opt/data/.env') as f:
    content = f.read()
# Find DEEPSEEK_API_KEY= value
m = re.search(r'DEEPSEEK_API_KEY=([^\n]+)', content)
if m:
    key = m.group(1).strip()
    import base64
    encoded = base64.b64encode(key.encode()).decode()
    print(f"B64:{encoded}")
else:
    print("NOT_FOUND")
