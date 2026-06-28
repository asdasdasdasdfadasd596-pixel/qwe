#!/bin/bash
set -e

cd /app

if [ ! -f start.sh ]; then
  echo "ERROR: /app/start.sh not found. Check that the repository was cloned correctly."
  exit 1
fi

sed -i 's/\r$//' start.sh
exec bash start.sh
