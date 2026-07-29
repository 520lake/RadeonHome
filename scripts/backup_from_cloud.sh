#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 HOST PORT" >&2
  exit 2
fi

HOST="$1"
PORT="$2"
BACKUP_ROOT="${RADEONHOME_BACKUP_ROOT:-$PWD/cloud-backups}"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
DESTINATION="${BACKUP_ROOT}/${TIMESTAMP}"

mkdir -p "${DESTINATION}"

rsync -az \
  --exclude ".venv/" \
  --exclude "__pycache__/" \
  --exclude "*.pyc" \
  -e "ssh -p ${PORT} -o BatchMode=yes" \
  "root@${HOST}:/persistent/projects/radeon-home/" "${DESTINATION}/"

echo "Backup saved to ${DESTINATION}"
