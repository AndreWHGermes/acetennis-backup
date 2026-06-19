# Docker PHP+MySQL Deployment on Root Server

Deploy a PHP+MySQL application for a newly registered domain using Docker containers on the root server.

## Docker Compose Setup

Create `/root/project-name/docker-compose.yml`:

```yaml
services:
  mysql:
    image: mysql:8.0
    container_name: project-mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: <generate_password>
      MYSQL_DATABASE: project_db
      MYSQL_USER: project_user
      MYSQL_PASSWORD: <generate_password>
    volumes:
      - project_mysql_data:/var/lib/mysql
    ports:
      - "127.0.0.1:3307:3306"
    networks:
      - project_net

  php-apache:
    image: php:8.2-apache
    container_name: project-php
    restart: unless-stopped
    volumes:
      - /var/www/project:/var/www/html
    ports:
      - "127.0.0.1:8081:80"
    depends_on:
      - mysql
    networks:
      - project_net

volumes:
  project_mysql_data:

networks:
  project_net:
    driver: bridge
```

## Deployment Steps

1. Copy compose file to server: `ssh root@server 'mkdir -p /root/project'`
2. Deploy: `ssh root@server 'cd /root/project && docker compose up -d'`
3. Copy app files to `/var/www/project/` on the host
4. Add Caddy config pointing to `localhost:8081` for the PHP container
5. Configure PHP container to install mysqli/pdo extensions if needed:
   ```bash
   docker exec project-php docker-php-ext-install mysqli pdo pdo_mysql
   docker exec project-php docker-php-ext-enable mysqli
   ```

## Caddy Config

```caddyfile
project.com {
    reverse_proxy localhost:8081
}

app.project.com {
    reverse_proxy localhost:8081
}
```

## Port Allocation Convention
- `:8081` — PHP (first project), `:8082` — PHP (second project), etc.
- `:3306` — MySQL (host), `:3307` — MySQL (first project container), etc.
- Always bind MySQL to `127.0.0.1` only (not exposed externally)
