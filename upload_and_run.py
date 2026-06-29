#!/usr/bin/env python3
"""Upload a PHP script to remote and execute it in the Docker container."""
import pexpect
import sys
import os

HOST = "91.132.57.16"
PASSW = "@ceTenn1s"
USER = "root"

# First, read the PHP script
with open('/tmp/update_page159.php', 'r') as f:
    php_script = f.read()

# Use a heredoc to write the file on the remote host
# Then copy it into the docker container and execute
script_path = '/root/update_page159.php'

child = pexpect.spawn(
    f"ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 {USER}@{HOST}",
    encoding='utf-8', timeout=30
)
child.expect('password:', timeout=10)
child.sendline(PASSW)
child.expect('[$#]', timeout=10)

# Write the PHP script file using tee
print("Uploading PHP script...")
# Use cat with heredoc
child.sendline(f"cat > {script_path} << 'PHPEOF'")
child.expect('PHPEOF', timeout=5)
child.sendline(php_script)
child.sendline('PHPEOF')
child.expect('[$#]', timeout=10)

# Verify it was written
child.sendline(f"wc -c {script_path}")
child.expect('[$#]', timeout=10)

# Copy to docker container
print("Copying to docker container...")
child.sendline(f"docker cp {script_path} wp-demo:/tmp/update_page159.php")
child.expect('[$#]', timeout=10)

# Execute inside docker
print("Executing PHP script...")
child.sendline("docker exec wp-demo php /tmp/update_page159.php")
child.expect(pexpect.EOF, timeout=30)
output = child.before.strip() if child.before else ""
print("Output:")
print(output)

# Check if it succeeded
if 'gbm-slider-free' in output and 'YES' in output:
    print("\n*** SUCCESS: Cover block with gbm-slider-free was added! ***")
else:
    print("\n*** Check output for errors ***")

# Now check the page via the browser
print("\nPage should be updated. Let's also verify the post content length")
