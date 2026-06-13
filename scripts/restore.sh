#!/bin/bash
BACKUP_FILE=$1

if [ -z "$BACKUP_FILE" ]; then
    echo "❌ Ошибка: укажите файл бэкапа"
    echo "Использование: ./scripts/restore.sh путь/к/бэкапу.db.gz"
    exit 1
fi

if [ ! -f "$BACKUP_FILE" ]; then
    echo "❌ Файл $BACKUP_FILE не найден"
    exit 1
fi

# Останавливаем приложение
if [ -f "app.pid" ]; then
    kill $(cat app.pid)
    sleep 2
fi

cp currencies.db "currencies.db.backup_$(date +%Y%m%d_%H%M%S).db"

if [[ "$BACKUP_FILE" == *.gz ]]; then
    gunzip -c "$BACKUP_FILE" > currencies.db
else
    cp "$BACKUP_FILE" currencies.db
fi

echo "✅ База данных восстановлена из $BACKUP_FILE"
./scripts/start.sh &