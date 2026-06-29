#!/bin/bash
export SSH_ASKPASS=/opt/data/askpass.sh
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=dummy:0
setsid ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -o PreferredAuthentications=password root@91.132.57.16 "$@"
