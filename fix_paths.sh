#!/bin/bash
cd /var/www/html/start
# Copy index.php to admin.php
cp index.php admin.php

# Fix all absolute paths in admin.php
sed -i 's|href="/admin.css"|href="admin.css"|g' admin.php
sed -i 's|src="/js/lucide.min.js"|src="js/lucide.min.js"|g' admin.php
sed -i "s|href='/editor.html'|href='editor.html'|g" admin.php
sed -i "s|href='/output/index.html'|href='output/index.html'|g" admin.php
sed -i "s|fetch('/api/|fetch('api/|g" admin.php
sed -i "s|window.open('/editor.html|window.open('editor.html|g" admin.php
sed -i "s|styles: \['/output/site.css'\], scripts: \['/js/lucide.min.js'\]|styles: ['output/site.css'], scripts: ['js/lucide.min.js']|g" admin.php

# Fix editor.html paths too
sed -i 's|href="/output/js/grapes.min.css"|href="output/js/grapes.min.css"|g' editor.html
sed -i 's|src="/js/lucide.min.js"|src="js/lucide.min.js"|g' editor.html
sed -i 's|src="/output/js/grapesjs.min.js"|src="output/js/grapesjs.min.js"|g' editor.html
sed -i "s|href='/'|href='admin.php'|g" editor.html
sed -i "s|fetch('/api/|fetch('api/|g" editor.html
sed -i "s|styles: \['/output/site.css'\], scripts: \['/js/lucide.min.js'\]|styles: ['output/site.css'], scripts: ['js/lucide.min.js']|g" editor.html

echo DONE
