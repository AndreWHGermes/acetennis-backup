#!/usr/bin/env python3
with open('/opt/bormostats/infra/docker/docker-compose.yml', 'r') as f:
    content = f.read()

old_volumes = '      - ../nginx/certs:/etc/nginx/certs'
new_volumes = '      - ../nginx/certs:/etc/nginx/certs\n      - ../nginx/.htpasswd:/etc/nginx/.htpasswd:ro'

assert old_volumes in content, "Volume mount not found"
content = content.replace(old_volumes, new_volumes)

with open('/opt/bormostats/infra/docker/docker-compose.yml', 'w') as f:
    f.write(content)

print('SUCCESS: docker-compose.yml updated')
