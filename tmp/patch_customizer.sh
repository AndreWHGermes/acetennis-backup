#!/bin/sh
FILE=/var/www/html/wp-content/themes/gblocks/inc/customizer.php
# Add return before the font choices section
sed -i 's/$font_choices_raw = gblocks_get_font_choices();/\t\/\/ DISABLED: custom sections moved to CSS files\n\treturn;\n\n&/' "$FILE"
echo "Done"
