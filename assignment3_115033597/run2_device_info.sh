#!/usr/bin/env bash
# Read device information after borrowing a unit; does not start/stop processes.
set -euo pipefail
if [[ $# -ne 2 ]]; then
  echo 'Usage: bash run2_device_info.sh USER DEVICE_IP'
  echo 'Example (replace values): bash run2_device_info.sh root 192.168.1.23'
  exit 2
fi
device_user=$1
device_address=$2
[[ "$device_user" =~ ^[a-zA-Z_][a-zA-Z0-9_-]*$ ]] || { echo 'Invalid user'; exit 2; }
[[ "$device_address" =~ ^[a-zA-Z0-9][a-zA-Z0-9.:-]*$ ]] || { echo 'Invalid address'; exit 2; }
course_key="$HOME/.ssh/course_run2_ed25519"
[[ -f "$course_key" ]] || { echo 'Dedicated course key not found'; exit 1; }
ssh -i "$course_key" -o IdentitiesOnly=yes -o ConnectTimeout=10 \
  "$device_user@$device_address" 'sh -s' <<'DEVICE_READ_ONLY'
printf 'Device system:\n'
uname -a
printf '\nPython:\n'
python3 --version 2>/dev/null || python --version
printf '\nOpenpilot checkout:\n'
if test -d /data/openpilot; then
  cd /data/openpilot || exit 1
  git describe --tags --always 2>/dev/null || true
  git log -1 --format='%h %s' 2>/dev/null || true
  test ! -f RELEASES.md || head -n 5 RELEASES.md
  printf '\nAvailable uiview scripts:\n'
  find selfdrive tools -name 'uiview*.py' 2>/dev/null || true
  printf '\nManager directories:\n'
  ls -d selfdrive/manager system/manager 2>/dev/null || true
else
  printf '/data/openpilot not found; ask TA for checkout path.\n'
fi
printf '\nDisableUpdates (read only):\n'
if test -f /data/params/d/DisableUpdates; then
  cat /data/params/d/DisableUpdates
  printf '\n'
else
  printf 'Parameter not found\n'
fi
DEVICE_READ_ONLY
