#!/bin/bash

DATE=$(date +%Y%m%d-%H%M)

mkdir -p backups

tar -czf backups/baseball-scanner-$DATE.tar.gz \
storage \
configs \
docker-compose.yml \
Caddyfile

echo "Backup created:"
echo "backups/baseball-scanner-$DATE.tar.gz"
