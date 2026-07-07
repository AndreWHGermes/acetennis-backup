"""LifeOS config — Telegram secrets & whitelist"""
import os

def _grab_lifeos_key():
    """Read LifeOS bot secret from companion file"""
    token_path = os.path.join(os.path.dirname(__file__), 'bot_token.txt')
    try:
        with open(token_path, 'r') as f:
            val = f.read().strip()
            return val if val else ''
    except FileNotFoundError:
        return ''

def _grab_allowed_tg_ids():
    """Read allowed Telegram user IDs from allowed_users.txt"""
    path = os.path.join(os.path.dirname(__file__), 'allowed_users.txt')
    ids = set()
    try:
        with open(path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    try:
                        ids.add(int(line))
                    except ValueError:
                        continue
    except FileNotFoundError:
        pass
    return ids
