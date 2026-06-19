# WordPress LEMP Stack — Docker Container Install (session 03.06.2026)

## Context

Installed on Hermes gateway container (Docker, s6-overlay, Debian-based).
All commands run as root inside the container or via `docker exec -u root -it <container>`.

## Step-by-step (proven to work)

### 1. Install stack packages
```bash
apt update -y
apt install -y nginx php-fpm php-mysql php-curl php-gd php-mbstring php-xml php-zip php-intl mariadb-server
```

### 2. Start services (no systemd!)
```bash
sudo /etc/init.d/mariadb start
sudo /etc/init.d/php8.4-fpm start   # adjust version! Check: ls /etc/init.d/php*
```

### 3. Create database + user
```bash
sudo mysql -e "CREATE DATABASE IF NOT EXISTS wordpress DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'wpuser'@'localhost' IDENTIFIED BY 'strong-password';"
sudo mysql -e "GRANT ALL PRIVILEGES ON wordpress.* TO 'wpuser'@'localhost';"
sudo mysql -e "FLUSH PRIVILEGES;"
```

### 4. Download WordPress
```bash
cd /tmp
wget https://wordpress.org/latest.tar.gz
tar -xzf latest.tar.gz
sudo rm -rf /var/www/html/*
sudo cp -r wordpress/* /var/www/html/
sudo chown -R www-data:www-data /var/www/html/
sudo chmod -R 755 /var/www/html/
```

### 5. Configure wp-config.php
```bash
# Copy sample
sudo cp /var/www/html/wp-config-sample.php /var/www/html/wp-config.php

# Set DB credentials
sudo sed -i "s/database_name_here/wordpress/" /var/www/html/wp-config.php
sudo sed -i "s/username_here/wpuser/" /var/www/html/wp-config.php
sudo sed -i "s/password_here/strong-password/" /var/www/html/wp-config.php

# Add salts
sudo curl -s https://api.wordpress.org/secret-key/1.1/salt/ | sudo tee -a /var/www/html/wp-config.php

# Enable direct filesystem access (avoids FTP prompts)
echo "define('FS_METHOD', 'direct');" | sudo tee -a /var/www/html/wp-config.php
```

### 6. Set up Nginx
Create `/etc/nginx/sites-available/default` with WordPress config (see wordpress-manager skill → templates/nginx-wordpress.conf).

```bash
sudo nginx -t
sudo nginx                   # first start
sudo nginx -s reload         # subsequent reloads
```

### 7. Install WP-CLI
```bash
curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar
chmod +x wp-cli.phar
sudo mv wp-cli.phar /usr/local/bin/wp
wp --info
```

### 8. Complete installation via WP-CLI
```bash
sudo -u www-data wp core install \
  --url="http://YOUR_IP_OR_DOMAIN" \
  --title="Site Name" \
  --admin_user=admin \
  --admin_password=strong-password \
  --admin_email=email@example.com \
  --path=/var/www/html
```

### 9. Install essential plugins
```bash
sudo -u www-data wp plugin install wordpress-seo --activate --path=/var/www/html
sudo -u www-data wp plugin install akismet --activate --path=/var/www/html
sudo -u www-data wp plugin install classic-editor --activate --path=/var/www/html
```

## Verification

```bash
# Check site serves
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://localhost
# Expected: 200 or 302

# Verifications
sudo mysql -e "SHOW DATABASES;" | grep wordpress    # DB exists
php -v | head -1                                      # PHP version
sudo -u www-data wp core version --path=/var/www/html # WP version
sudo -u www-data wp plugin list --path=/var/www/html  # Active plugins
```

## Known Pitfalls

- **systemctl doesn't exist** — use `/etc/init.d/` scripts for MariaDB and PHP-FPM
- **PHP-FPM version discovery** — `ls /etc/init.d/php*` to find installed version
- **Nginx won't start if config is invalid** — always run `nginx -t` first
- **WP-CLI needs www-data** — always prefix with `sudo -u www-data`
- **Salts regenerate** — use `curl ... secret-key/1.1/salt/` for fresh install