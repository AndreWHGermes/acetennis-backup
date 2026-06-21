# Email IMAP Management (Gmail App Password)

## Access via App Password

Gmail REST APIs (Drive, Photos, Calendar) require OAuth 2.0 — App Password does NOT work.
But IMAP and SMTP (reading/sending email) DO work with App Password.

```python
import imaplib, smtplib

# Connect
mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
mail.login("username@gmail.com", "app_password_16_chars_no_spaces")
mail.select("INBOX")

# Search by sender
status, msgs = mail.search(None, '(FROM "spamdomain.com")')

# Get count
count = len(msgs[0].split())
print(f"Found: {count}")

# Delete
mail.store("1:*", '+FLAGS', '\\Deleted')
mail.expunge()
```

## SMTP (send mail)
```python
import smtplib
server = smtplib.SMTP("smtp.gmail.com", 587)
server.starttls()
server.login("email", "app_password")
server.send_message(msg)
server.quit()
```

## Bulk delete patterns

### By domain
```python
domains = ['spam1.com', 'spam2.ru']
for domain in domains:
    status, msgs = mail.search(None, f'(FROM "{domain}")')
    if msgs[0]:
        mail.store(b','.join(msgs[0].split()), '+FLAGS', '\\Deleted')
mail.expunge()
```

### Clean entire inbox
```python
mail.store("1:*", '+FLAGS', '\\Deleted')  # Trash
mail.select("Trash")
mail.store("1:*", '+FLAGS', '\\Deleted')  # Permanent
mail.expunge()
```

## List-Unsubscribe
To auto-unsubscribe from mailings, extract the URL from the `List-Unsubscribe` header:
```python
re.search(r'<https?://[^>]+>', header_value)
# or
re.search(r'<mailto:[^>]+>', header_value)
```

## Caveats
- Gmail folder names are localized (use `mail.list()` to discover)
- IMAP session has a ~30 min idle timeout
- Bulk operations on 27K+ emails take 2-3 minutes
- IMAP search filters are OR'd by default — use separate SEARCH calls per domain
