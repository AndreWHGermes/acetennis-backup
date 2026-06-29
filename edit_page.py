#!/usr/bin/env python3
"""SSH to remote host and edit WordPress page content."""
import pexpect
import sys
import re

HOST = "91.132.57.16"
PASSWORD = "@ceTenn1s"
USER = "root"
PORT = "22"

# The new Cover block with free slider to insert
new_cover_block = """<!-- wp:cover {"overlayColor":"accent","style":{"color":{"gradient":"linear-gradient(135deg,#ccfbf1 0%,#e0f2fe 100%)"}},"dimRatio":20,"minHeight":200,"align":"full","tagName":"div"} -->
<div class="wp-block-cover" style="min-height:200px">
  <span aria-hidden="true" class="wp-block-cover__background has-accent-background-color has-background-dim-20 has-background-dim"></span>
  <div class="wp-block-cover__inner-container">
    <!-- wp:heading {"level":3} -->
    <h3 class="wp-block-heading">🎯 Cover + Free-слайдер — свободное листание</h3>
    <!-- /wp:heading -->
    <!-- wp:group {"className":"gbm-slider-free","layout":{"type":"flex","flexWrap":"nowrap"}} -->
    <div class="wp-block-group gbm-slider-free">
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 1</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 1 — свободное листание</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 2</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 2 — инерционное листание</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 3</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 3 — без пагинации</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 4</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 4 — свободный скролл</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
      <!-- wp:group {"className":"bm-card-stack"} -->
      <div class="wp-block-group bm-card-stack">
        <!-- wp:heading {"level":3} -->
        <h3 class="wp-block-heading">Слайд 5</h3>
        <!-- /wp:heading -->
        <!-- wp:paragraph -->
        <p>Описание слайда 5 — как scroll но через Swiper</p>
        <!-- /wp:paragraph -->
      </div>
      <!-- /wp:group -->
    </div>
    <!-- /wp:group -->
  </div>
</div>
<!-- /wp:cover -->"""

def ssh_exec(command):
    """Execute a command via SSH and return output."""
    child = pexpect.spawn(f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 {USER}@{HOST} '{command}'", 
                          encoding='utf-8', timeout=30)
    i = child.expect(['password:', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
    if i == 0:
        child.sendline(PASSWORD)
        child.expect(pexpect.EOF, timeout=30)
    return child.before.strip()

def ssh_exec_php(php_code):
    """Execute PHP code inside the docker container."""
    # Escape single quotes for the shell command
    escaped = php_code.replace("'", "'\\''")
    cmd = f"docker exec wp-demo php -r '{escaped}'"
    return ssh_exec(cmd)

# Step 1: Get current post content
print("=== Step 1: Getting current post content ===")
get_content_cmd = "echo get_post(159)->post_content;"
content = ssh_exec_php(get_content_cmd)
print(f"Current content length: {len(content)} chars")
print("Content preview (first 200 chars):", content[:200])
print("Content preview (last 200 chars):", content[-200:])

# Step 2: Save backup
print("\n=== Step 2: Saving backup ===")
backup_cmd = """
file_put_contents('/tmp/page159_bak.txt', get_post(159)->post_content);
echo 'Backup saved: ' . strlen(get_post(159)->post_content) . ' chars';
"""
result = ssh_exec_php(backup_cmd)
print(result)

# Step 3: Find the marker and insert before it
print("\n=== Step 3: Inserting new block before heading ===")
marker = 'После Cover — обычный контент'

if marker in content:
    # Find position of the marker
    idx = content.find(marker)
    before = content[:idx]
    after = content[idx:]
    
    # Insert new cover block before the heading
    new_content = before + new_cover_block + "\n\n" + after
    print(f"New content length: {len(new_content)} chars")
    
    # Escape for PHP string
    escaped_new = new_content.replace("'", "\\'")
    escaped_new = escaped_new.replace("\\n", "\\\\n")
    
    update_cmd = f"""
$new_content = '{escaped_new}';
$post_id = 159;
$result = wp_update_post(array(
    'ID' => $post_id,
    'post_content' => $new_content
), true);
if (is_wp_error($result)) {{
    echo 'Error: ' . $result->get_error_message();
}} else {{
    echo 'Post updated successfully. New content length: ' . strlen(get_post($post_id)->post_content) . ' chars';
}}
"""
    result = ssh_exec_php(update_cmd)
    print(result)
else:
    print(f"ERROR: Marker '{marker}' not found in content!")
    sys.exit(1)

# Step 4: Verify
print("\n=== Step 4: Verification ===")
verify_cmd = """
$content = get_post(159)->post_content;
echo 'Length: ' . strlen($content) . ' chars\\n';
echo 'Contains gbm-slider-free: ' . (strpos($content, 'gbm-slider-free') !== false ? 'YES' : 'NO') . '\\n';
echo 'Contains Cover+Free: ' . (strpos($content, 'Cover + Free-слайдер') !== false ? 'YES' : 'NO') . '\\n';
"""
result = ssh_exec_php(verify_cmd)
print(result)

print("\n=== DONE ===")
