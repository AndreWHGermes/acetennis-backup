#!/bin/bash
# Create user-facing index.html that redirects to output/index.html
cd /var/www/html/start

# Copy output/index.html as the main page
cp output/index.html index.html

# Create .htaccess
cat > .htaccess << 'EOF'
Options -Indexes
DirectoryIndex index.html index.php
EOF

# Clean up old garbage
rm -rf admin.php.bak2 index.php.bak2 editor_new.html 2>/dev/null

# Fix permissions
chown -R www-data:www-data .
chmod -R u+rwX,go+rX .

echo ALL_DONE
ls -la
