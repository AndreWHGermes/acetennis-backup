#!/usr/bin/env python3
with open('/opt/bormostats/infra/nginx/nginx.conf', 'r') as f:
    content = f.read()

old_ui = '    # Frontend static files (built React SPA)\n    location /ui/ {\n      alias /usr/share/nginx/html/ui/;\n      index index.html;\n      try_files $uri $uri/ /ui/index.html;\n    }'

new_ui = '    # Frontend static files (built React SPA)\n    location /ui/ {\n      auth_basic "BormoStats Dashboard";\n      auth_basic_user_file /etc/nginx/.htpasswd;\n      alias /usr/share/nginx/html/ui/;\n      index index.html;\n      try_files $uri $uri/ /ui/index.html;\n    }'

assert old_ui in content, "UI block not found"
content = content.replace(old_ui, new_ui)

old_api = '    # API proxy\n    location /api/ {\n      proxy_http_version 1.1;\n      proxy_set_header Host $host;\n      proxy_set_header X-Real-IP $remote_addr;\n      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n      proxy_set_header X-Forwarded-Proto http;\n      proxy_pass http://backend_upstream;\n    }'

new_api = '    # API proxy\n    location /api/ {\n      auth_basic "BormoStats Dashboard";\n      auth_basic_user_file /etc/nginx/.htpasswd;\n      proxy_http_version 1.1;\n      proxy_set_header Host $host;\n      proxy_set_header X-Real-IP $remote_addr;\n      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n      proxy_set_header X-Forwarded-Proto http;\n      proxy_pass http://backend_upstream;\n    }'

assert old_api in content, "API block not found"
content = content.replace(old_api, new_api)

with open('/opt/bormostats/infra/nginx/nginx.conf', 'w') as f:
    f.write(content)

print('SUCCESS: nginx.conf updated')
