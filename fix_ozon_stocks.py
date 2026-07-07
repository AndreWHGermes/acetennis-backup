#!/usr/bin/env python3
"""Fix Ozon stocks parser for new API format."""
import sys

path = "/opt/bormostats/collectors/ozon/client.py"
with open(path) as f:
    content = f.read()

old_start = '    def stocks(self, limit: int = 1000) -> list[dict[str, Any]]:'

idx = content.find(old_start)
if idx < 0:
    print("ERROR: function not found")
    sys.exit(1)

end_idx = content.find('\n    def ', idx + 10)
if end_idx < 0:
    end_idx = content.find('\nclass ', idx + 10)
if end_idx < 0:
    end_idx = len(content)

new_func = '''    def stocks(self, limit: int = 1000) -> list[dict[str, Any]]:
        body = {"limit": max(1, min(limit, 1000)), "offset": 0}
        payload = self.http.post(endpoints.STOCKS_PATH, headers=self._headers(), json=body)
        if isinstance(payload, dict):
            result = payload.get("result")
            if isinstance(result, dict):
                rows = result.get("rows")
                if isinstance(rows, list):
                    return [item for item in rows if isinstance(item, dict)]
                items = result.get("items")
                if isinstance(items, list):
                    return [item for item in items if isinstance(item, dict)]
            if isinstance(result, list):
                return [item for item in result if isinstance(item, dict)]
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]
        return []

'''

content = content[:idx] + new_func + content[end_idx:]

with open(path, 'w') as f:
    f.write(content)

print("OK: Ozon stocks parser updated")
