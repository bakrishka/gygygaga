#!/bin/bash
BACKUP_DIR="./backups"
DB_PATH="./currencies.db"
DATE=$(date +%Y%m%d_%H%M%S)
MAX_BACKUPS=30

mkdir -p "$BACKUP_DIR"

cp "$DB_PATH" "$BACKUP_DIR/currencies_backup_$DATE.db"
echo "✅ Создан бэкап: $BACKUP_DIR/currencies_backup_$DATE.db"

# Сжатие
gzip "$BACKUP_DIR/currencies_backup_$DATE.db"

# Удаление старых бэкапов
cd "$BACKUP_DIR"
ls -t currencies_backup_*.db.gz 2>/dev/null | tail -n +$((MAX_BACKUPS + 1)) | xargs -r rm