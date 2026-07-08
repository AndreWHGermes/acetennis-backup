# APK/XAPK Analysis for SaaS Self-Hosting Evaluation

## When to use this

The user asks about a specific SaaS they're using ("can we steal/copy this to our server?"). The SaaS has a mobile app (Android APK/XAPK). Analyzing the app reveals the backend architecture, API endpoints, and tech stack.

## XAPK format

XAPK (used by APKPure) is a ZIP containing:
- `<package-name>.apk` — main APK
- `manifest.json` — metadata (package name, version, permissions, split APKs)
- `config.*.apk` — resource split APKs (language, density)
- `icon.png`

## Extraction workflow

```python
import zipfile, json, re

# Step 1: Open XAPK as ZIP
with zipfile.ZipFile('app.xapk', 'r') as z:
    # Step 2: Read manifest
    manifest = json.loads(z.read('manifest.json'))
    print(manifest['package_name'], manifest['version_name'])

    # Step 3: Extract main APK
    apk_data = z.read('com.example.app.apk')
    with open('/tmp/app.apk', 'wb') as f:
        f.write(apk_data)

# Step 4: Analyze APK
with zipfile.ZipFile('/tmp/app.apk', 'r') as z:
    names = z.namelist()

    # Check for Capacitor (Ionic hybrid app)
    if 'assets/capacitor.config.json' in names:
        config = json.loads(z.read('assets/capacitor.config.json'))
        print('Ionic/Capacitor app:', config.get('appName'))

    # Step 5: Find JS bundle
    js_files = [n for n in names if n.endswith('.js')]
    main_js = [n for n in js_files if 'main' in n][0]
    js_data = z.read(main_js).decode('utf-8', errors='replace')

    # Step 6: Extract API endpoints
    urls = re.findall(r'[\"\'](https?://[^\"\' ]*)[\"\']', js_data)
    api_urls = [u for u in urls if 'api' in u]
    print('API endpoints:', api_urls)

    # Step 7: Extract Firebase config
    for key in ['apiKey', 'authDomain', 'projectId']:
        matches = re.findall(rf'{key}["\']?\s*[:=]\s*["\']([^"\']+)["\']', js_data)
        if matches:
            print(f'{key}: {matches[0]}')

    # Step 8: Extract app routes (Angular/Ionic routing)
    routes = re.findall(r'path:\s*"([^"]+)"', js_data)
    print('App routes:', routes)
```

## What to look for

### 1. API endpoints
- `api.<domain>.com` — REST API
- `wg.<domain>.com` — WebSocket gateway
- `media.<domain>.com` — file/media storage
- `pay.<domain>.com` — payment subsystem
- `my.<domain>.com` — web client/studio cabinet

### 2. Firebase services
- Auth: Firebase Auth (email, phone, social login)
- Database: Firestore or Realtime Database
- Storage: Firebase Storage for media
- Push: Firebase Cloud Messaging (FCM)

### 3. App architecture clues
- **Capacitor/ionic** → hybrid web app, Angular-based, REST API backend
- **React Native** → JavaScript bundle, could use Firebase or custom API
- **Native (Kotlin/Java)** → look in `classes.dex` for Retrofit/OkHttp calls
- **Flutter** → look in `lib/` for Dart code

### 4. Key data model indicators from routes
- Schedule/calendar pages → booking slots system
- Club details → multi-club architecture
- Subscription management → recurring billing model
- Chat → real-time messaging
- Certificates → gift card system

## Determining self-hosting feasibility

| Finding | Conclusion |
|---------|-----------|
| Open source (GitHub/GitLab) | ✅ Clone and self-host |
| Binary available but closed source | ❌ Cannot self-host; rebuild needed |
| Only cloud SaaS, mobile app exists | ❌ Closed backend; can analyze for spec only |
| Self-hosted version available (Docker, npm) | ✅ Deploy on own server |

## Example output (Sport Priority)

From APK analysis of `com.sportpriority.app` v4.5.3:

```
API: https://api.sportpriority.com/v1/
Web: https://my.sportpriority.com
Pay: https://pay.sportpriority.com/
Media: https://media.sportpriority.com/img/
WS: https://wg.sportpriority.com/
Firebase: sport-priority-services.firebaseapp.com
App type: Ionic/Capacitor (Angular hybrid)
Pages: schedule, clubs, coaches, subscriptions, profile, chat, certificates
```

Verdict: **closed SaaS** → rebuild with FastAPI + FullCalendar.js or use Easy!Appointments

## Pitfalls

- **Minified JS is hard to read** — don't try to understand the full codebase. Just extract URLs, config keys, and route names.
- **Not all APKs use Capacitor** — check `classes.dex` for native apps. Use `androguard` or `jadx` if needed.
- **API endpoints may be constructed dynamically** — concatenation or template literals make regex harder. Look for `baseUrl` or `constant` declarations.
- **Multiple split APKs** — XAPK may contain several `.apk` files. The base one (`com.*.apk`) has the JS/code; config ones are just resources.
- **Firebase config is public** — the `apiKey` in a Firebase config is not a secret (it's a client-side identifier). Don't try to "steal" it; it's locked to Firebase project by authorized domains.
