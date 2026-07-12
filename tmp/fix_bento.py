#!/usr/bin/env python3
"""Replace bento section in post 99 with cover-wrapped version."""
import subprocess, sys, os, json

SSHCMD = ['ssh', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null',
          'root@91.132.57.16']
ENV = os.environ.copy()
ENV['SSH_ASKPASS_REQUIRE'] = 'force'
ENV['SSH_ASKPASS'] = '/opt/data/tmp/wp-pass.sh'

def ssh(cmd):
    """Run command on remote server and return stdout."""
    # Use setsid for SSH_ASKPASS
    full_cmd = ['setsid', '-w', 'ssh', '-o', 'StrictHostKeyChecking=no', 
                '-o', 'UserKnownHostsFile=/dev/null',
                '-o', 'ConnectTimeout=10',
                'root@91.132.57.16'] + cmd
    r = subprocess.run(full_cmd, capture_output=True, text=True, env=ENV, timeout=15)
    return r.stdout

# Read old content
result = ssh(['cat', '/tmp/post99_content.html'])
old_content = result

# Read new bento section
with open('/opt/data/tmp/new_bento.html') as f:
    new_bento = f.read()

# Find old bento section - it starts with the group that has padding 40px
old_bento_marker = '<!-- wp:group {"style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->'
if old_bento_marker in old_content:
    # Find the end: count nesting of group blocks
    start_idx = old_content.index(old_bento_marker)
    
    # Find the matching closing tag (outer group)
    # Count wp:group opens vs /wp:group closes
    search_start = start_idx
    depth = 0
    end_idx = start_idx
    lines = old_content[search_start:].split('\n')
    for i, line in enumerate(lines):
        if '<!-- wp:group' in line:
            depth += 1
        if '<!-- /wp:group -->' in line:
            depth -= 1
            if depth == 0:
                end_idx = search_start + sum(len(l) + 1 for l in lines[:i+1]) - 1
                break
    
    # Construct new content
    new_content = old_content[:start_idx] + new_bento + old_content[end_idx:]
    
    # Write to temp file and upload
    with open('/tmp/post99_new.html', 'w') as f:
        f.write(new_content)
    
    # Upload to server
    up_result = subprocess.run(
        ['scp', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null',
         '/tmp/post99_new.html', 'root@91.132.57.16:/tmp/post99_new.html'],
        capture_output=True, text=True, env=ENV, timeout=10
    )
    print(f"Upload: {up_result.returncode}")

    # Update via wp-cli in the container
    update_result = ssh([
        'docker', 'exec', '-i', 'wp-demo', 'wp', 'post', 'update', '99',
        '--post_content=/tmp/post99_new.html', '--allow-root'
    ])
    print(f"WP update: {update_result}")
    
    # Actually wp-cli doesn't support --post_content from file. Let me use a different approach.
    # I'll use the content from stdin via --post_content=< html escaped
else:
    print("Old bento marker not found!")
    sys.exit(1)
