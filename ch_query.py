import subprocess, json

ssh_key = "/opt/data/home/.ssh/id_ed25519"
host = "91.132.57.16"

# Create a script that runs on the host
remote_script = """
PASSWORD=$(grep CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2)
docker exec bormostats-clickhouse-1 clickhouse-client -u analytics_app --password "$PASSWORD" -d mp_analytics -q "
SELECT 
    marketplace, 
    account_id, 
    count() as sales_count,
    round(sum(price_gross), 0) as total_revenue
FROM stg_sales 
WHERE day >= '2026-06-01'
GROUP BY marketplace, account_id 
ORDER BY marketplace, account_id
"
"""

cmd = [
    "ssh", "-i", ssh_key,
    "-o", "StrictHostKeyChecking=no",
    "-o", "UserKnownHostsFile=/dev/null",
    f"root@{host}",
    "bash", "-s"
]

result = subprocess.run(cmd, input=remote_script, capture_output=True, text=True, timeout=30)
print("STDOUT:", result.stdout)
print("STDERR:", result.stderr[:500] if result.stderr else "")
print("Exit:", result.returncode)
