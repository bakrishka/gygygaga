# Руководство пользователя Currency Exchange API

## Для кого это руководство
- Разработчики, интегрирующие API в свои приложения
- Администраторы, управляющие курсами валют
- Тестировщики, проверяющие работу системы

## Быстрый старт

### 1. Проверка работы сервера
```bash
curl http://localhost:8000/

2. Получение всех валют
curl http://localhost:8000/currencies

3. Конвертация 100 USD в EUR
curl "http://localhost:8000/exchange?from=USD&to=EUR&amount=100"

Полная документация API
Валюты (Currencies)
GET /currencies — список всех активных валют
GET /currency/{code} — получить одну валюту
POST /currencies — создать валюту (требует аутентификации администратора)

Курсы обмена (Exchange Rates)
GET /exchangeRates — список всех курсов
GET /exchangeRate/{pair} — курс по паре (например, USDEUR)
POST /exchangeRates — создать новый курс

Конвертация
GET /exchange?from=USD&to=EUR&amount=100 — конвертировать валюту

Административные эндпоинты (требуют Basic Auth)
PATCH /admin/currency/{code}/deactivate — деактивировать валюту
PATCH /admin/currency/{code}/activate — активировать валюту
POST /admin/reset-rates — сбросить все курсы
GET /admin/stats — статистика системы

Мобильные клиенты (требуют API Key)
GET /mobile/rates — упрощённый список курсов (с заголовком Authorization: Bearer <API_KEY>)
