import sys
content = open(sys.argv[1]).read()

# Replace constrained group with grid group inside the Bento cover
old = '<!-- wp:cover {"customOverlayColor":"#f0f4f8","isUserOverlayColor":true,"minHeight":50,"minHeightUnit":"vh","isDark":false,"align":"full"} -->\n<div class="wp-block-cover alignfull is-light" style="min-height:50vh"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-100 has-background-dim" style="background-color:#f0f4f8"></span><div class="wp-block-cover__inner-container"><!-- wp:group {"layout":{"type":"constrained"}} -->\n<div class="wp-block-group">'

new = '<!-- wp:cover {"customOverlayColor":"#f0f4f8","isUserOverlayColor":true,"minHeight":50,"minHeightUnit":"vh","isDark":false,"align":"full"} -->\n<div class="wp-block-cover alignfull is-light" style="min-height:50vh"><span aria-hidden="true" class="wp-block-cover__background has-background-dim-100 has-background-dim" style="background-color:#f0f4f8"></span><div class="wp-block-cover__inner-container"><!-- wp:group {"layout":{"type":"grid","columnCount":1}} -->\n<div class="wp-block-group">'

if old in content:
    content = content.replace(old, new, 1)
    open(sys.argv[1], 'w').write(content)
    print(f"OK: replaced constrained with grid. New size: {len(content)} bytes")
else:
    print("ERROR: Old marker not found!")
    print("Searching for 'constrained' in file...")
    idx = content.find("constrained")
    print(f"Found 'constrained' at pos {idx}")
    if idx > 0:
        print(repr(content[max(0,idx-100):idx+100]))
