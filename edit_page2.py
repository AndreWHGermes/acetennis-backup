#!/usr/bin/env python3
"""SSH to remote host and edit WordPress page content via PHP scripts."""
import pexpect
import sys
import os

HOST = "91.132.57.16"
PASSWORD="@ceTenn1s"
USER = "root"

def ssh_exec(command):
    """Execute a command via SSH and return output."""
    child = pexpect.spawn(f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 {USER}@{HOST} {command!r}", 
                          encoding='utf-8', timeout=30)
    i = child.expect(['password:', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
    if i == 0:
        child.sendline(PASSWORD)
        child.expect(pexpect.EOF, timeout=30)
    output = child.before.strip() if child.before else ""
    return output

def ssh_put_content(remote_path, content):
    """Write content to a remote file via SSH."""
    # Use a heredoc approach
    escaped = content.replace("'", "'\\''")
    cmd = f"cat > {remote_path} << 'ENDOFFILE'\n{content}\nENDOFFILE"
    child = pexpect.spawn(f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 {USER}@{HOST}", 
                          encoding='utf-8', timeout=30)
    i = child.expect(['password:', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
    if i == 0:
        child.sendline(PASSWORD)
        child.expect(pexpect.EOF, timeout=5)
    child.sendline(cmd)
    child.expect(pexpect.EOF, timeout=10)
    return child.before.strip() if child.before else ""

def ssh_exec_remote(remote_script):
    """Execute a PHP script that's already on the remote host inside docker."""
    # Copy the script to docker first
    copy_cmd = f"docker cp {remote_script} wp-demo:/tmp/script.php"
    out = ssh_exec(copy_cmd)
    # Execute it
    run_cmd = f"docker exec wp-demo php /tmp/script.php"
    result = ssh_exec(run_cmd)
    return result

# Step 1: First, let's get the post content
print("=== Step 1: Getting current post content ===")

get_content_script = """<?php
$post = get_post(159);
$content = $post->post_content;
echo "CONTENT_START\\n";
echo $content;
echo "\\nCONTENT_END\\n";
echo "LENGTH: " . strlen($content) . "\\n";
?>"""

# Write the PHP script locally
with open("/tmp/get_content.php", "w") as f:
    f.write(get_content_script)

# Use scp-like approach - write content via SSH heredoc
content_script_escaped = get_content_script.replace("'", "'\\''")
# Actually, let's try writing locally and using a different method
# Let me try to just run the PHP inline with proper escaping

# Simpler approach: use single quotes for the PHP code
cmd = '''docker exec wp-demo php -r '
$post = get_post(159);
echo "LENGTH:" . strlen($post->post_content);
echo "\\n";
echo "HAS_COVER:" . (strpos($post->post_content, "wp-block-cover") !== false ? "YES" : "NO");
echo "\\n";
echo "HAS_SLIDER:" . (strpos($post->post_content, "gbm-slider") !== false ? "YES" : "NO");
echo "\\n";
echo "HAS_AFTER:" . (strpos($post->post_content, "После Cover") !== false ? "YES" : "NO");
echo "\\n";
' '''

print(f"Running: docker exec wp-demo php -r '...'")
child = pexpect.spawn(f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 {USER}@{HOST}", 
                      encoding='utf-8', timeout=30)
i = child.expect(['password:', pexpect.EOF, pexpect.TIMEOUT], timeout=10)
if i == 0:
    child.sendline(PASSWORD)
child.expect('[$#]', timeout=10)

# Send the command
child.sendline(cmd)
child.expect(pexpect.EOF, timeout=30)
output = child.before.strip() if child.before else ""
print(output)
