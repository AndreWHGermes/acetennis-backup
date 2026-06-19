#!/bin/bash
# SSH wrapper for root access to host 91.132.57.16
# Uses sshpass (installed in container)
# Usage: bash ssh-root.sh "command"
#    or: bash ssh-root.sh          (interactive shell)

PASSWORD="@ceTenn1s"
HOST="root@91.132.57.16"

if [ -z "$1" ]; then
    # Interactive shell
    sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no "$HOST"
else
    # Run command
    sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no "$HOST" "$@"
fi
