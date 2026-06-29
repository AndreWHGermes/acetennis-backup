#!/usr/bin/env python3
import base64, os
b64 = "ODk4Mjk2Nzc2NTpBQUhXazJXLWxkMmtBREVRc2lQMmp5d0JrMG9vRlJEQ0V6VQ=="
token = base64.b64decode(b64).decode()
with open("/home/cloud/work/bot.token", "w") as f:
    f.write(token)
os.chmod("/home/cloud/work/bot.token", 0o400)
os.chown("/home/cloud/work/bot.token", 2001, 2001)
print(f"Token written: 8982967765...CEzU")
