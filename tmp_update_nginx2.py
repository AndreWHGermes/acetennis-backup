#!/usr/bin/env python3
with open('/opt/bormostats/infra/nginx/nginx.conf', 'r') as f:
    content = f.read()

# Add auth_basic to /ui/ location
old_ui = '    # Dashboard UI static files\n    location /ui/ {\n      alias /usr/share/nginx/html/ui/;\n      index index.html;\n      try_files $uri $uri/ /ui/index.html;\n    }'

new_ui = '    # Dashboard UI static files\n    location /ui/ {\n      auth_basic "BormoStats Dashboard";\n      auth_basic_user_file /etc/nginx/.htpasswd;\n      alias /usr/share/nginx/html/ui/;\n      index index.html;\n      try_files $uri $uri/ /ui/index.html;\n    }'

assert old_ui in content, "UI block not found"
content = content.replace(old_ui, new_ui)

# Add auth_basic to / location (API proxy)
old_root = '    # API proxy\n    location / {\n      proxy_http_version 1.1;\n      proxy_set_header Host $host;\n      proxy_set_header X-Real-IP $remote_addr;\n      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n      proxy_set_header X-Forwarded-Proto $scheme;\n      proxy_set_header Upgrade $http_upgrade;\n      proxy_set_header Connection $connection_upgrade;\n      proxy_pass http://backend_upstream;\n    }'

new_root = '    # API proxy\n    location / {\n      auth_basic "BormoStats Dashboard";\n      auth_basic_user_file /etc/nginx/.htpasswd;\n      proxy_http_version 1.1;\n      proxy_set_header Host $host;\n      proxy_set_header X-Real-IP $remote_addr;\n      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n      proxy_set_header X-Forwarded-Proto $scheme;\n      proxy_set_header Upgrade $http_upgrade;\n      proxy_set_header Connection $connection_upgrade;\n      proxy_pass http://backend_upstream;\n    }'

assert old_root in content, "Root location block not found"
content = content.replace(old_root, new_root)

# Also add health as a pass-through without auth (so health checks still work)
old_health = '    # Health check endpoint\n    location = /health {\n      proxy_http_version 1.1;\n      proxy_set_header Host $host;\n      proxy_set_header X-Real-IP $remote_addr;\n      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n      proxy_set_header X-Forwarded-Proto $scheme;\n      proxy_pass http://backend_upstream;\n    }'

new_health = '    # Health check endpoint (no auth required)\n    location = /health {\n      auth_basic off;\n      proxy_http_version 1.1;\n      proxy_set_header Host $host;\n      proxy_set_header X-Real-IP $remote_addr;\n      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n      proxy_set_header X-Forwarded-Proto $scheme;\n      proxy_pass http://backend_upstream;\n    }'

assert old_health in content, "Health block not found"
content = content.replace(old_health, new_health)

with open('/opt/bormostats/infra/nginx/nginx.conf', 'w') as f:
    f.write(content)

print('SUCCESS: nginx.conf updated')
