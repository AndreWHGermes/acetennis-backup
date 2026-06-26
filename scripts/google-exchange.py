#!/opt/hermes/.venv/bin/python3
"""Exchange auth code for refresh token"""

import json
import sys
import os

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/photoslibrary",
    "https://www.googleapis.com/auth/photoslibrary.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]

CREDENTIALS_FILE = "/opt/data/state/google_oauth.json"
TOKEN_FILE = "/opt/data/state/google_token.json"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: google-exchange.py <auth_code>")
        sys.exit(1)
    
    auth_code = sys.argv[1].strip()
    
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"
    
    # Exchange the auth code for tokens
    try:
        flow.fetch_token(code=auth_code)
    except Warning as w:
        print("Scope change warning (non-fatal):", str(w)[:200])
    except Exception as e:
        print("Token exchange error:", str(e)[:300])
        # Try anyway - the token might still be available
    
    # Get credentials
    creds = flow.credentials
    
    if not creds:
        print("FATAL: No credentials received")
        sys.exit(1)
    
    token_data = {
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "scopes": list(creds.scopes) if creds.scopes else SCOPES,
        "expiry": creds.expiry.isoformat() if creds.expiry else None,
    }
    
    # Save token
    with open(TOKEN_FILE, "w") as f:
        json.dump(token_data, f, indent=2)
    
    print("✅ Token saved!")
    print("   Refresh:", creds.refresh_token[:25] + "..." if creds.refresh_token else "NONE")
    print("   Scopes:", list(creds.scopes)[:5], "...")
    
    # Test
    print()
    print("Testing services...")
    
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import AuthorizedSession
    
    # Gmail
    gmail_session = AuthorizedSession(creds)
    resp = gmail_session.get("https://gmail.googleapis.com/gmail/v1/users/me/profile")
    if resp.status_code == 200:
        print(" ✅ Gmail:", resp.json().get("emailAddress", "OK"))
    else:
        print(" ❌ Gmail:", resp.status_code, resp.text[:100])
    
    # Drive
    drive_session = AuthorizedSession(creds)
    resp = drive_session.get("https://www.googleapis.com/drive/v3/about?fields=user,storageQuota")
    if resp.status_code == 200:
        d = resp.json()
        print(" ✅ Drive:", d.get("user", {}).get("displayName", "OK"))
    else:
        print(" ❌ Drive:", resp.status_code, resp.text[:100])
    
    # Photos
    photos_session = AuthorizedSession(creds)
    resp = photos_session.get("https://photoslibrary.googleapis.com/v1/albums?pageSize=5")
    if resp.status_code == 200:
        print(" ✅ Photos:", len(resp.json().get("albums", [])), "albums")
    else:
        print(" ❌ Photos:", resp.status_code, resp.text[:100])
    
    # Calendar
    cal_session = AuthorizedSession(creds)
    resp = cal_session.get("https://www.googleapis.com/calendar/v3/users/me/calendarList?maxResults=5")
    if resp.status_code == 200:
        print(" ✅ Calendar:", len(resp.json().get("items", [])), "calendars")
    else:
        print(" ❌ Calendar:", resp.status_code, resp.text[:100])
