## Установка systemd-сервиса (Linux)

1. Скопировать файл сервиса:
   ```bash
   sudo cp systemd/currency-exchange.service /etc/systemd/system/

2. Перезагрузить systemd: 
sudo systemctl daemon-reload

3. Включить автозапуск:
sudo systemctl enable currency-exchange

4. Запустить сервис:
sudo systemctl start currency-exchange

5. Проверить статус:
sudo systemctl status currency-exchange

6. Смотреть логи в реальном времени:
sudo journalctl -u currency-exchange -f



## 10.3. Docker-конфигурация

### Зачем нужен Docker
Контейнеризация решает проблему «на моём компьютере работает, а на сервере — нет».

### Созданные файлы
- `Dockerfile` — инструкция сборки контейнера
- `docker-compose.yml` — удобный запуск и управление

### Основные команды
```bash
docker-compose up -d          # Запуск
docker-compose logs -f        # Логи
docker-compose down           # Остановка