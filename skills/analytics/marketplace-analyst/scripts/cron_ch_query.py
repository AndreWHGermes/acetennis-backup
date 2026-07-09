#!/usr/bin/env python3
"""
ClickHouse query helper for cron scripts.
Reads CH_PASSWORD from inside the SSH session (avoids quoting/shell-expansion issues).
Usage:
    python3 cron_ch_query.py "SELECT today()"
    python3 cron_ch_query.py "SELECT day, sum(qty) FROM mrt_sales_daily WHERE day >= today() - 7 GROUP BY day"
"""
import subprocess, sys

SSH_KEY = "/opt/data/home/.ssh/id_ed25519"
SSH_HOST = "172.17.0.1"  # fallback: 91.132.57.16
SSH_OPTS = "-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null"

def ch_query(sql):
    """Run a ClickHouse query via SSH heredoc. Returns list of output lines."""
    # Single-quoted HEREDOC delimiter prevents bash expansion of $() inside SQL
    bash_script = (
        '#!/bin/bash\n'
        'PWD=$(grep CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2)\n'
        'docker exec bormostats-clickhouse-1 clickhouse-client -u analytics_app '
        '--password "$PWD" -d mp_analytics -q ' + repr(sql + " FORMAT PrettyCompact") + '\n'
    )
    cmd = 'ssh -i ' + SSH_KEY + ' ' + SSH_OPTS + ' root@' + SSH_HOST + ' bash -s'
    r = subprocess.run(cmd, shell=True, input=bash_script, capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        sys.stderr.write("CH_ERR: " + r.stderr[:300] + "\n")
        return []
    return [l.strip() for l in r.stdout.split('\n') if l.strip()]

if __name__ == '__main__':
    sql = sys.argv[1] if len(sys.argv) > 1 else 'SELECT today()'
    for line in ch_query(sql):
        print(line)
