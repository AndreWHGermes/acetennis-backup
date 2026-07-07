import subprocess, json

# Read token
with open('/opt/data/lifeos/bot_token.txt') as f:
    token = f.read().strip()

# Set menu button
data = {
    "menu_button": {
        "type": "web_app",
        "text": "🌿 LifeOS",
        "web_app": {
            "url": "https://lifeos.91.132.57.16.nip.io/lifeos/"
        }
    }
}
payload = json.dumps(data).encode()

req = subprocess.run([
    'curl', '-s', '-X', 'POST',
    f'https://api.telegram.org/bot{token}/setChatMenuButton',
    '-H', 'Content-Type: application/json',
    '-d', json.dumps(data)
], capture_output=True, text=True)
print("setChatMenuButton:", req.stdout)

# Verify
req2 = subprocess.run([
    'curl', '-s',
    f'https://api.telegram.org/bot{token}/getChatMenuButton'
], capture_output=True, text=True)
print("getChatMenuButton:", req2.stdout)
