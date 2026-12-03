#!/bin/bash
# Push a local file to the Raspberry Pi (${PI_USER:-pi}@${PI_HOST:-<PI_HOST>}) via scp.
set -e

PI_USER=${PI_USER:-pi}
PI_HOST=${PI_HOST:?set PI_HOST to Raspberry Pi IP/hostname}
KEY=${PI_KEY:-~/.ssh/pi_key}

LOCAL="${1:?usage: pi_push.sh <local> <remote-abs-path>}"
REMOTE="${2:?usage: pi_push.sh <local> <remote-abs-path>}"

scp -i "$KEY" -o StrictHostKeyChecking=no "$LOCAL" "$PI_USER@$PI_HOST:$REMOTE"
echo "pi_push: $LOCAL -> $REMOTE"
