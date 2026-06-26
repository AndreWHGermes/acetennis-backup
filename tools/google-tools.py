#!/opt/hermes/.venv/bin/python3
"""Google Services — агентский интерфейс к Gmail, Drive, Calendar

Использование:
  google-tools.py gmail --action list --limit 5          # Последние письма
  google-tools.py gmail --action send --to user@... --subject "..." --body "..."
  google-tools.py drive --action list --limit 10        # Файлы на диске
  google-tools.py drive --action upload --file /path    # Загрузить файл
  google-tools.py drive --action read --id <file_id>    # Прочитать файл
  google-tools.py calendar --action list --limit 5      # События календаря
  google-tools.py calendar --action create --summary "..." --date "2026-06-25"
  google-tools.py status                                # Проверка всех сервисов
"""

import json
import sys
import os
import argparse
from datetime import datetime, timedelta

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request, AuthorizedSession

TOKEN_FILE = "/opt/data/state/google_token.json"

def get_creds():
    """Get Google OAuth credentials with automatic refresh."""
    if not os.path.exists(TOKEN_FILE):
        print(f"❌ Token file not found: {TOKEN_FILE}")
        print("   Run google-oauth.py first to get a refresh token.")
        sys.exit(1)
    
    with open(TOKEN_FILE) as f:
        token_data = json.load(f)
    
    creds = Credentials.from_authorized_user_info(token_data)
    
    # Auto-refresh if expired
    if creds.expired:
        creds.refresh(Request())
        # Save refreshed token
        new_data = json.loads(creds.to_json())
        with open(TOKEN_FILE, "w") as f:
            json.dump(new_data, f, indent=2)
    
    return creds


def cmd_status(args=None):
    """Check all Google services."""
    creds = get_creds()
    session = AuthorizedSession(creds)
    results = {}
    
    # Gmail
    r = session.get("https://gmail.googleapis.com/gmail/v1/users/me/profile")
    results["gmail"] = r.status_code == 200
    
    # Drive
    r = session.get("https://www.googleapis.com/drive/v3/about?fields=user")
    results["drive"] = r.status_code == 200
    
    # Calendar
    r = session.get("https://www.googleapis.com/calendar/v3/users/me/calendarList?maxResults=1")
    results["calendar"] = r.status_code == 200
    
    # Photos (usually blocked)
    r = session.get("https://photoslibrary.googleapis.com/v1/albums?pageSize=1")
    results["photos"] = r.status_code == 200
    
    print("📊 Google Services Status")
    print(f"   Email: magilanss80@gmail.com")
    print(f"   Scopes: {len(creds.scopes)} scopes")
    print()
    for service, ok in results.items():
        status = "✅ OK" if ok else "❌ Blocked"
        print(f"   {status}  {service}")
    
    # Show account info
    r = session.get("https://gmail.googleapis.com/gmail/v1/users/me/profile")
    if r.status_code == 200:
        profile = r.json()
        print(f"\n   Account: {profile.get('emailAddress', 'N/A')}")
        print(f"   Messages total: {profile.get('messagesTotal', 'N/A')}")
        print(f"   Threads total: {profile.get('threadsTotal', 'N/A')}")


def cmd_gmail(args):
    """Gmail operations."""
    creds = get_creds()
    session = AuthorizedSession(creds)
    
    if args.action == "list":
        query = args.query or ""
        r = session.get(
            "https://gmail.googleapis.com/gmail/v1/users/me/messages",
            params={"maxResults": args.limit, "q": query},
        )
        if r.status_code != 200:
            print(f"❌ Error: {r.status_code} {r.text[:200]}")
            return
        
        data = r.json()
        messages = data.get("messages", [])
        print(f"📧 Last {len(messages)} messages{' (query: ' + query + ')' if query else ''}")
        print()
        
        for msg in messages:
            # Get message details
            mr = session.get(
                f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{msg['id']}",
                params={"format": "full"},
            )
            if mr.status_code == 200:
                payload = mr.json().get("payload", {})
                # Collect headers from all parts
                header_list = payload.get("headers", [])
                headers = {}
                for h in header_list:
                    headers[h["name"]] = h.get("value", "?")
                
                # Also check inside parts
                for part in payload.get("parts", []):
                    for h in part.get("headers", []):
                        if h["name"] not in headers:
                            headers[h["name"]] = h.get("value", "?")
                
                date_raw = headers.get("Date", "?").split("+")[0].strip() if "?" not in headers.get("Date", "?") else "?"
                print(f"   From: {headers.get('From', '?')}")
                print(f"   Subject: {headers.get('Subject', '(no subject)')}")
                print(f"   Date: {date_raw}")
                print()
    
    elif args.action == "send":
        if not args.to or not args.subject or not args.body:
            print("❌ --to, --subject, --body required for send")
            return
        
        from email.mime.text import MIMEText
        import base64
        
        msg = MIMEText(args.body, "plain" if not args.html else "html")
        msg["To"] = args.to
        msg["Subject"] = args.subject
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        
        r = session.post(
            "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
            json={"raw": raw},
        )
        
        if r.status_code == 200:
            print(f"✅ Email sent to {args.to}")
            print(f"   Subject: {args.subject}")
        else:
            print(f"❌ Error: {r.status_code} {r.text[:200]}")
    
    elif args.action == "read":
        if not args.id:
            print("❌ --id required")
            return
        
        r = session.get(
            f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{args.id}",
            params={"format": "full"},
        )
        if r.status_code == 200:
            msg = r.json()
            headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
            print(f"From: {headers.get('From', '?')}")
            print(f"Subject: {headers.get('Subject', '(no subject)')}")
            print(f"Date: {headers.get('Date', '?')}")
            print()
            
            # Extract body
            parts = msg["payload"].get("parts", [msg["payload"]])
            for part in parts:
                if part.get("mimeType") == "text/plain" and "data" in part.get("body", {}):
                    import base64
                    text = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
                    print(text[:2000])
                    break
        else:
            print(f"❌ Error: {r.status_code} {r.text[:200]}")


def cmd_drive(args):
    """Drive operations."""
    creds = get_creds()
    session = AuthorizedSession(creds)
    
    if args.action == "list":
        r = session.get(
            "https://www.googleapis.com/drive/v3/files",
            params={
                "pageSize": min(args.limit, 100),
                "fields": "files(id,name,mimeType,size,modifiedTime)",
                "orderBy": "modifiedTime desc",
            },
        )
        if r.status_code != 200:
            print(f"❌ Error: {r.status_code} {r.text[:200]}")
            return
        
        data = r.json()
        files = data.get("files", [])
        if not files:
            print("📁 No files found")
            return
        
        print(f"📁 Last {len(files)} files:")
        for f in files:
            size = f.get("size", "?")
            if size != "?":
                size = int(size)
                if size > 1024 * 1024:
                    size = f"{size/1024/1024:.1f} MB"
                elif size > 1024:
                    size = f"{size/1024:.1f} KB"
                else:
                    size = f"{size} B"
            mime = f.get("mimeType", "?").split("/")[-1]
            print(f"   📄 {f['name']} ({mime}, {size})")
            print(f"      ID: {f['id']}")
            print()
    
    elif args.action == "upload":
        if not args.file:
            print("❌ --file required for upload")
            return
        
        if not os.path.exists(args.file):
            print(f"❌ File not found: {args.file}")
            return
        
        file_name = os.path.basename(args.file)
        file_size = os.path.getsize(args.file)
        
        # Determine MIME type
        mime_types = {
            ".py": "text/x-python",
            ".html": "text/html",
            ".css": "text/css",
            ".js": "application/javascript",
            ".md": "text/markdown",
            ".json": "application/json",
            ".yaml": "text/yaml",
            ".yml": "text/yaml",
            ".txt": "text/plain",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
            ".pdf": "application/pdf",
            ".zip": "application/zip",
        }
        ext = os.path.splitext(file_name)[1].lower()
        mime = mime_types.get(ext, "application/octet-stream")
        
        # Upload via multipart
        import requests as req
        
        # First create metadata
        metadata = {"name": file_name, "mimeType": mime}
        
        # Simple resumable upload
        from googleapiclient.http import MediaFileUpload
        from googleapiclient.discovery import build
        
        service = build("drive", "v3", credentials=creds, static_discovery=False)
        media = MediaFileUpload(args.file, mimetype=mime, resumable=True)
        file = service.files().create(body=metadata, media_body=media, fields="id,name").execute()
        
        print(f"✅ Uploaded: {file.get('name')}")
        print(f"   ID: {file.get('id')}")
        print(f"   Size: {file_size:,} bytes")
    
    elif args.action == "download":
        if not args.id:
            print("❌ --id required for download")
            return
        
        r = session.get(
            f"https://www.googleapis.com/drive/v3/files/{args.id}",
            params={"fields": "id,name,mimeType,size,modifiedTime"},
        )
        if r.status_code != 200:
            print(f"❌ Error: {r.status_code}")
            return
        
        info = r.json()
        mime = info.get("mimeType", "")
        name = info.get("name", "download")
        
        # Export Google Doc/Sheet to readable format
        if mime == "application/vnd.google-apps.document":
            out = name.rsplit(".", 1)[0] + ".txt"
            cr = session.get(f"https://www.googleapis.com/drive/v3/files/{args.id}/export?mimeType=text/plain")
            if cr.status_code == 200:
                with open(out, "w") as f:
                    f.write(cr.text)
                print(f"✅ Exported Doc → {out} ({len(cr.text):,} chars)")
        elif mime == "application/vnd.google-apps.spreadsheet":
            out = name.rsplit(".", 1)[0] + ".csv"
            cr = session.get(f"https://www.googleapis.com/drive/v3/files/{args.id}/export?mimeType=text/csv")
            if cr.status_code == 200:
                with open(out, "w") as f:
                    f.write(cr.text)
                print(f"✅ Exported Sheet → {out} ({len(cr.text):,} chars)")
        elif mime.startswith("text/") or mime in ["application/json", "application/javascript"]:
            cr = session.get(f"https://www.googleapis.com/drive/v3/files/{args.id}?alt=media")
            if cr.status_code == 200:
                with open(name, "w") as f:
                    f.write(cr.text)
                print(f"✅ Downloaded: {name} ({len(cr.text):,} chars)")
        else:
            print(f"   Binary file. Use 'read' to see metadata first.")
    
    elif args.action == "read":
        if not args.id:
            print("❌ --id required for read")
            return
        
        r = session.get(
            f"https://www.googleapis.com/drive/v3/files/{args.id}",
            params={"fields": "id,name,mimeType,size,modifiedTime"},
        )
        if r.status_code != 200:
            print(f"❌ Error: {r.status_code}")
            return
        
        info = r.json()
        print(f"📄 {info.get('name', 'N/A')}")
        mime = info.get("mimeType", "")
        mime_label = {"vnd.google-apps.document": "Google Doc", 
                       "vnd.google-apps.spreadsheet": "Google Sheet",
                       "vnd.google-apps.presentation": "Google Slides"}.get(
            mime.split("/")[-1] if "/" in mime else "", mime.split("/")[-1])
        print(f"   Type: {mime_label}")
        print(f"   Modified: {info.get('modifiedTime', '?').split('.')[0]}")
        
        # Show content for text/sheets/docs
        if mime == "application/vnd.google-apps.document":
            cr = session.get(f"https://www.googleapis.com/drive/v3/files/{args.id}/export?mimeType=text/plain")
            if cr.status_code == 200:
                print(f"\n--- Content ---")
                print(cr.text[:2000])
        elif mime == "application/vnd.google-apps.spreadsheet":
            cr = session.get(f"https://www.googleapis.com/drive/v3/files/{args.id}/export?mimeType=text/csv")
            if cr.status_code == 200:
                lines = cr.text.strip().split("\n")
                print(f"\n--- Sheet (first {min(20, len(lines))} of {len(lines)} rows) ---")
                for line in lines[:20]:
                    print(f"   {line}")
        elif mime.startswith("text/") or mime in ["application/json", "application/javascript"]:
            cr = session.get(f"https://www.googleapis.com/drive/v3/files/{args.id}?alt=media")
            if cr.status_code == 200:
                print(f"\n--- Content ---")
                print(cr.text[:2000])
    
    elif args.action == "create-doc":
        name = args.name or "Untitled Document"
        content = args.content or ""
        
        service = build("drive", "v3", credentials=creds, static_discovery=False)
        
        # Create Google Doc
        doc = service.files().create(
            body={"name": name, "mimeType": "application/vnd.google-apps.document"},
            fields="id,name",
        ).execute()
        
        print(f"✅ Created Google Doc: {doc.get('name')}")
        print(f"   ID: {doc.get('id')}")
        
        # Add content via Docs API if provided
        if content:
            try:
                docs_service = build("docs", "v1", credentials=creds, static_discovery=False)
                requests_body = [{
                    "insertText": {
                        "location": {"index": 1},
                        "text": content
                    }
                }]
                docs_service.documents().batchUpdate(
                    documentId=doc.get("id"),
                    body={"requests": requests_body}
                ).execute()
                print(f"   Content: {len(content)} chars written")
            except Exception as e:
                print(f"   Content write: {str(e)[:80]} (Doc created but empty)")
    
    elif args.action == "create-sheet":
        name = args.name or "Untitled Sheet"
        
        service = build("drive", "v3", credentials=creds, static_discovery=False)
        sheet = service.files().create(
            body={"name": name, "mimeType": "application/vnd.google-apps.spreadsheet"},
            fields="id,name",
        ).execute()
        
        print(f"✅ Created Google Sheet: {sheet.get('name')}")
        print(f"   ID: {sheet.get('id')}")
        
        # Add initial data if provided via --rows
        if args.rows:
            try:
                sheets_service = build("sheets", "v4", credentials=creds, static_discovery=False)
                data = [row.split(",") for row in args.rows.split(";")]
                sheets_service.spreadsheets().values().update(
                    spreadsheetId=sheet.get("id"),
                    range="A1",
                    valueInputOption="USER_ENTERED",
                    body={"values": data}
                ).execute()
                print(f"   Rows written: {len(data)}")
            except Exception as e:
                print(f"   Data write: {str(e)[:80]}")


def cmd_calendar(args):
    """Calendar operations."""
    creds = get_creds()
    session = AuthorizedSession(creds)
    
    if args.action == "list":
        now = datetime.utcnow().isoformat() + "Z"
        later = (datetime.utcnow() + timedelta(days=7)).isoformat() + "Z"
        
        r = session.get(
            "https://www.googleapis.com/calendar/v3/calendars/primary/events",
            params={
                "maxResults": args.limit,
                "timeMin": now,
                "timeMax": later,
                "orderBy": "startTime",
                "singleEvents": "true",
            },
        )
        if r.status_code != 200:
            print(f"❌ Error: {r.status_code} {r.text[:200]}")
            return
        
        data = r.json()
        events = data.get("items", [])
        
        if not events:
            print("📅 No upcoming events")
            return
        
        print(f"📅 Upcoming events ({len(events)}):")
        for ev in events:
            start = ev.get("start", {}).get("dateTime") or ev.get("start", {}).get("date", "?")
            summary = ev.get("summary", "(No title)")
            print(f"   📌 {start[:19]} — {summary}")
    
    elif args.action == "create":
        if not args.summary:
            print("❌ --summary required for create")
            return
        
        date = args.date or datetime.utcnow().strftime("%Y-%m-%d")
        event = {
            "summary": args.summary,
            "description": args.description or "",
            "start": {"date": date},
            "end": {"date": date},
        }
        
        r = session.post(
            "https://www.googleapis.com/calendar/v3/calendars/primary/events",
            json=event,
        )
        if r.status_code == 200:
            print(f"✅ Event created: {args.summary}")
            print(f"   Date: {date}")
            print(f"   Link: {r.json().get('htmlLink', 'N/A')}")
        else:
            print(f"❌ Error: {r.status_code} {r.text[:200]}")


def cmd_docs(args):
    """Google Docs operations."""
    creds = get_creds()
    
    from googleapiclient.discovery import build
    
    if args.action == "create":
        name = args.name or "Untitled Document"
        content = args.content or ""
        
        service = build("drive", "v3", credentials=creds, static_discovery=False)
        doc = service.files().create(
            body={"name": name, "mimeType": "application/vnd.google-apps.document"},
            fields="id,name",
        ).execute()
        
        print(f"✅ Created Google Doc: {doc.get('name')}")
        print(f"   ID: {doc.get('id')}")
        print(f"   URL: https://docs.google.com/document/d/{doc.get('id')}")
        
        if content:
            try:
                docs = build("docs", "v1", credentials=creds, static_discovery=False)
                docs.documents().batchUpdate(
                    documentId=doc["id"],
                    body={"requests": [{"insertText": {"location": {"index": 1}, "text": content}}]}
                ).execute()
                print(f"   Content: {len(content)} chars written")
            except Exception as e:
                print(f"   Content write: {str(e)[:80]}")
    
    elif args.action == "read":
        if not args.id:
            print("❌ --id required")
            return
        try:
            docs = build("docs", "v1", credentials=creds, static_discovery=False)
            doc = docs.documents().get(documentId=args.id).execute()
            print(f"📄 {doc.get('title', 'N/A')}")
            print(f"   ID: {args.id}")
            # Extract text from document body
            content = doc.get("body", {}).get("content", [])
            print(f"\n--- Content ({len(content)} elements) ---")
            for el in content[:50]:
                if "paragraph" in el:
                    for pe in el["paragraph"].get("elements", []):
                        if "textRun" in pe:
                            print(pe["textRun"].get("content", ""), end="")
        except Exception as e:
            print(f"❌ Error: {str(e)[:150]}")


def cmd_sheets(args):
    """Google Sheets operations."""
    creds = get_creds()
    
    from googleapiclient.discovery import build
    
    if args.action == "create":
        name = args.name or "Untitled Sheet"
        
        service = build("drive", "v3", credentials=creds, static_discovery=False)
        sheet = service.files().create(
            body={"name": name, "mimeType": "application/vnd.google-apps.spreadsheet"},
            fields="id,name",
        ).execute()
        
        print(f"✅ Created Google Sheet: {sheet.get('name')}")
        print(f"   ID: {sheet.get('id')}")
        print(f"   URL: https://docs.google.com/spreadsheets/d/{sheet.get('id')}")
        
        if args.rows:
            try:
                sheets = build("sheets", "v4", credentials=creds, static_discovery=False)
                data = [row.split(",") for row in args.rows.split(";")]
                sheets.spreadsheets().values().update(
                    spreadsheetId=sheet["id"],
                    range=args.range,
                    valueInputOption="USER_ENTERED",
                    body={"values": data}
                ).execute()
                print(f"   Data: {len(data)} rows written")
            except Exception as e:
                print(f"   Data write: {str(e)[:80]}")
    
    elif args.action == "values":
        if not args.id:
            print("❌ --id required")
            return
        try:
            sheets = build("sheets", "v4", credentials=creds, static_discovery=False)
            result = sheets.spreadsheets().values().get(
                spreadsheetId=args.id,
                range=args.range,
            ).execute()
            values = result.get("values", [])
            if not values:
                print("📊 Empty sheet")
                return
            print(f"📊 Sheet ({len(values)} rows x {max(len(r) for r in values)} cols):")
            for i, row in enumerate(values):
                print(f"   {i+1}. {' | '.join(str(c) for c in row[:8])}")
        except Exception as e:
            print(f"❌ Error: {str(e)[:150]}")
    
    elif args.action == "update":
        if not args.id or not args.rows:
            print("❌ --id and --rows required")
            return
        try:
            sheets = build("sheets", "v4", credentials=creds, static_discovery=False)
            data = [row.split(",") for row in args.rows.split(";")]
            sheets.spreadsheets().values().update(
                spreadsheetId=args.id,
                range=args.range,
                valueInputOption="USER_ENTERED",
                body={"values": data}
            ).execute()
            print(f"✅ Updated: {len(data)} rows at {args.range}")
        except Exception as e:
            print(f"❌ Error: {str(e)[:150]}")


def main():
    parser = argparse.ArgumentParser(description="Google Services for AI Agents")
    parser.add_argument("service", choices=["gmail", "drive", "calendar", "docs", "sheets", "status"],
                        help="Google service to use")
    parser.add_argument("--action", choices=["list", "send", "read", "upload", "download", "create",
                                              "create-doc", "create-sheet", "values", "update"],
                        default="list", help="Action to perform")
    parser.add_argument("--limit", type=int, default=5, help="Max results")
    parser.add_argument("--query", default="", help="Search query (Gmail)")
    parser.add_argument("--to", default="", help="Recipient email (send)")
    parser.add_argument("--subject", default="", help="Email subject (send)")
    parser.add_argument("--body", default="", help="Email body (send)")
    parser.add_argument("--html", action="store_true", help="HTML email (send)")
    parser.add_argument("--file", default="", help="File path (upload)")
    parser.add_argument("--id", default="", help="Message/File ID (read)")
    parser.add_argument("--summary", default="", help="Event summary (calendar)")
    parser.add_argument("--description", default="", help="Event description (calendar)")
    parser.add_argument("--date", default="", help="Event date YYYY-MM-DD (calendar)")
    parser.add_argument("--name", default="", help="Document/Sheet name")
    parser.add_argument("--content", default="", help="Document content")
    parser.add_argument("--rows", default="", help="Sheet data: \"h1,h2;v1,v2\" (semicolons=rows, commas=cells)")
    parser.add_argument("--range", default="A1", help="Sheet range (e.g. A1:C10)")
    
    args = parser.parse_args()
    
    handlers = {
        "status": cmd_status,
        "gmail": cmd_gmail,
        "drive": cmd_drive,
        "calendar": cmd_calendar,
        "docs": cmd_docs,
        "sheets": cmd_sheets,
    }
    
    handlers[args.service](args)


if __name__ == "__main__":
    main()
