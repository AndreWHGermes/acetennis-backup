#!/usr/bin/env python3
"""Fetch product cost data from Google Sheets using saved OAuth token."""
import json, os, urllib.request, urllib.parse

SPREADSHEET_ID = "13ZQuN547mXROIsQAHW58N6Z9E36usTnatE0lq3t2eGg"
SHEET_NAME = "Себес-20260518"
TOKEN_PATH = "/opt/data/state/google_token.json"
OAUTH_PATH = "/opt/data/state/google_oauth.json"

# Load existing token
with open(TOKEN_PATH) as f:
    token_data = json.load(f)
with open(OAUTH_PATH) as f:
    oauth_data = json.load(f)["installed"]

print(f"Token expiry: {token_data.get('expiry', 'unknown')}")
print(f"Token scopes: {token_data.get('scopes', [])}")

# Check if token is expired and refresh if needed
def refresh_token():
    """Refresh the Google OAuth token."""
    data = urllib.parse.urlencode({
        "client_id": oauth_data["client_id"],
        "client_secret": oauth_data["client_secret"],
        "refresh_token": token_data["refresh_token"],
        "grant_type": "refresh_token",
    }).encode()
    
    req = urllib.request.Request(
        oauth_data["token_uri"],
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp = urllib.request.urlopen(req)
    result = json.loads(resp.read())
    
    if "access_token" in result:
        # Update token
        token_data["token"] = result["access_token"]
        if "expires_in" in result:
            from datetime import datetime, timedelta, timezone
            token_data["expiry"] = (datetime.now(timezone.utc) + timedelta(seconds=result["expires_in"])).isoformat()
        with open(TOKEN_PATH, "w") as f:
            json.dump(token_data, f, indent=2)
        print(f"Token refreshed! New expiry: {token_data.get('expiry')}")
    
    return result.get("access_token", token_data.get("token"))

# Refresh to get a fresh access token
access_token = refresh_token()
print(f"Access token: {access_token[:30]}...{access_token[-10:]}")

# Now fetch the sheet data using Google Sheets API v4
url = f"https://sheets.googleapis.com/v4/spreadsheets/{SPREADSHEET_ID}/values/{urllib.parse.quote(SHEET_NAME)}?majorDimension=ROWS&valueRenderOption=UNFORMATTED_VALUE"

req = urllib.request.Request(
    url,
    headers={"Authorization": f"Bearer {access_token}"},
)
resp = urllib.request.urlopen(req)
data = json.loads(resp.read())

values = data.get("values", [])
print(f"\nRows: {len(values)}")
print(f"Cols: {len(values[0]) if values else 0}")

# Print header
if values:
    print(f"\nHeader row: {values[0]}")
    print(f"\nFirst 5 data rows:")
    for row in values[1:6]:
        print(f"  {row}")

# Print all rows to see the data
print(f"\n=== ALL ROWS ===")
for i, row in enumerate(values):
    print(f"  {i}: {row}")

# Save to JSON for processing
output = {
    "header": values[0] if values else [],
    "rows": values[1:] if len(values) > 1 else [],
}
with open("/tmp/cost_data.json", "w") as f:
    json.dump(output, f, indent=2, ensure_ascii=False)
print(f"\nSaved to /tmp/cost_data.json ({len(output['rows'])} rows)")
