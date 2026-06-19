# Hosting Deliverables on WordPress (Model ZIP & APK)

Your WordPress site can host both the Vosk model ZIP and the APK binary.
WordPress blocks .apk files by MIME type — use disguise strategy below.

## Hosting Vosk Model ZIP

### Workflow

1. Prepare the ZIP locally (trimmed model, no graph/):
   ```
   cd /path/to/model-ru/
   zip -r -9 /tmp/vosk-model.zip . -x "*/graph/*"
   # Result: ~24 MB for vosk-model-small-ru-0.22 grammar-mode
   ```

2. Upload via XML-RPC (Python 3):
   ```python
   import base64, urllib.request
   with open('/tmp/vosk-model.zip', 'rb') as f:
       data = f.read()
   b64 = base64.b64encode(data).decode()
   
   xml_body = f"""<?xml version="1.0"?>
   <methodCall>
     <methodName>wp.uploadFile</methodName>
     <params>
       <param><value><int>1</int></value></param>
       <param><value><string>admin</string></value></param>
       <param><value><string>{PASSWORD}</string></value></param>
       <param><value><struct>
         <member><name>name</name><value><string>vosk-model.zip</string></value></member>
         <member><name>type</name><value><string>application/zip</string></value></member>
         <member><name>bits</name><value><base64>{b64}</base64></value></member>
         <member><name>overwrite</name><value><boolean>1</boolean></value></member>
       </struct></value></param>
     </params>
   </methodCall>"""
   req = urllib.request.Request('https://example.com/xmlrpc.php',
       data=xml_body.encode(), headers={'Content-Type': 'text/xml'})
   resp = urllib.request.urlopen(req, timeout=60)
   print(resp.read().decode())
   ```

3. Get the URL from the XML-RPC response.

4. Verify:
   ```
   curl -sI "https://example.com/wp-content/uploads/2026/06/vosk-model.zip"
   # Expect: HTTP/2 200, content-length: ~24MB, content-type: application/zip
   ```

5. Update config.dart:
   ```dart
   static const String modelUrl = "https://example.com/wp-content/uploads/2026/06/vosk-model.zip";
   static const int modelSizeMb = 23;
   ```

## Hosting APK (overrides Telegram's 50 MB limit)

Telegram Bot API limits file delivery to 50 MB. When your APK exceeds this,
deliver through WordPress instead.

### Strategy: Disguise APK as ZIP

WordPress blocks .apk uploads via MIME-type check. Workaround:

1. Upload with .zip extension and application/zip type:
   ```python
   # Only change: name="hermes-voice-v5.2.0.zip", type="application/zip"
   xml_body = f"""<?xml version="1.0"?>
   <methodCall>
     <methodName>wp.uploadFile</methodName>
     <params>
       <param><value><int>1</int></value></param>
       <param><value><string>admin</string></value></param>
       <param><value><string>{PASSWORD}</string></value></param>
       <param><value><struct>
         <member><name>name</name><value><string>hermes-voice-v5.2.0.zip</string></value></member>
         <member><name>type</name><value><string>application/zip</string></value></member>
         <member><name>bits</name><value><base64>{b64}</base64></value></member>
         <member><name>overwrite</name><value><boolean>1</boolean></value></member>
       </struct></value></param>
     </params>
   </methodCall>"""
   ```

2. User-side install:
   - Open the WordPress URL in phone browser -> downloads as .zip
   - Open Downloads folder -> rename from .zip to .apk
   - Click to install -> standard Android APK installer

3. Alternative: upload via SCP to nginx root (if available):
   ```
   sudo cp app-release.apk /var/www/html/hermes-voice-v5.2.0.apk
   ```
   (Will have ERR_SSL_PROTOCOL_ERROR if Caddy enforces HTTPS with self-signed cert.)

### When to use WordPress delivery

| APK size | Strategy | Notes |
|----------|----------|-------|
| < 50 MB | Telegram MEDIA | Fast, no browser needed |
| 50-200 MB | WordPress .zip disguise | User renames after download |
| > 200 MB | Not viable through WP | Need dedicated CDN or direct download |

## Critical pitfalls (both ZIP and APK)

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| Missing <base64> tag in XML-RPC | File uploaded but size=0 | Always wrap bits in <base64> not <string> |
| Old URL (without /2026/06/) | 404 Not Found | WP adds date-based subfolder; check URL returned |
| ZIP > PHP upload_max_filesize | Silent truncation | Check php.ini limit (usually 32 MB) |
| Using REST API instead of XML-RPC | 401/500 errors | Use xmlrpc.php wp.uploadFile, not /wp/v2/media |
| Orphaned 0-byte attachments | Failed upload leftover | Use wp.deletePost XML-RPC before retry |
| APK blocked by WordPress MIME check | 500 error | Upload as .zip, user renames on phone |
