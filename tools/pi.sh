#!/bin/bash
# Direct SSH to Raspberry Pi 5 (${PI_USER:-pi}@${PI_HOST:-<PI_HOST>}).
set -e

PI_USER=${PI_USER:-pi}
PI_HOST=${PI_HOST:?set PI_HOST to Raspberry Pi IP/hostname}
KEY=${PI_KEY:-~/.ssh/pi_key}
SSH_CMD="ssh -i $KEY -o StrictHostKeyChecking=no -o ConnectTimeout=5 $PI_USER@$PI_HOST"

pi_epoch=$(date +%s)

do_sync() {
  $SSH_CMD "sudo date -s @$pi_epoch >/dev/null; date -u"
}

if [ "$1" = "sync" ]; then
  do_sync
  exit 0
fi

$SSH_CMD "$@"

