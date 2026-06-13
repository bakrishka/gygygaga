"""
Главный файл приложения Currency Exchange API.
Содержит все REST API эндпоинты.
"""

from contextlib import asynccontextmanager
from decimal import Decimal
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import calculator, crud
from app.database import Base, engine, get_db
from app.schemas import (
    CurrencyCreate,
    CurrencyResponse,
    ExchangeRateCreate,
    ExchangeRateResponse,
    ExchangeRateUpdate,
    ExchangeResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Создание таблиц БД при старте приложения"""
    print("🚀 Запуск приложения...")
    Base.metadata.create_all(bind=engine)
    print("✅ Таблицы созданы (или уже существуют)")
    yield
    print("🛑 Остановка приложения")


app = FastAPI(
    title="Currency Exchange API",
    description="""
    API для конвертации валют с поддержкой прямого, обратного и кросс-курсов.
    """,
    version="1.0.0",
    lifespan=lifespan,
)

from fastapi.middleware.cors import CORSMiddleware

# Настройка CORS — разрешаем доступ с определённых доменов
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",      # React / фронтенд (разработка)
        "http://127.0.0.1:3000",
        "https://yourdomain.com",     # Production домен (замени на свой)
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# ========== Корневой эндпоинт ==========


@app.get("/", tags=["System"])
def root():
    """Информация о сервере"""
    return {
        "api": "Currency Exchange API",
        "version": "1.0.0",
        "endpoints": {
            "currencies": "/currencies",
            "exchange_rates": "/exchangeRates",
            "convert": "/exchange?from=USD&to=EUR&amount=100",
            "docs": "/docs",
        },
    }


# ========== Эндпоинты для валют (Currencies) ==========


@app.get(
    "/currencies",
    response_model=List[CurrencyResponse],
    tags=["Currencies"],
    summary="Получить список всех валют",
)
def get_currencies(db: Session = Depends(get_db)):
    """GET /currencies — список всех валют"""
    return crud.get_all_currencies(db)


@app.get(
    "/currency/{code}",
    response_model=CurrencyResponse,
    tags=["Currencies"],
    summary="Получить одну валюту по коду",
)
def get_currency(code: str, db: Session = Depends(get_db)):
    """GET /currency/USD — получить валюту по коду"""
    currency = crud.get_currency_by_code(db, code)
    if not currency:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Валюта с кодом {code} не найдена",
        )
    return currency


@app.post(
    "/currencies",
    response_model=CurrencyResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Currencies"],
    summary="Создать новую валюту",
)
def create_currency(currency: CurrencyCreate, db: Session = Depends(get_db)):
    """POST /currencies — создание новой валюты"""
    try:
        return crud.create_currency(db, currency)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Валюта с кодом {currency.code} уже существует",
        )


# ========== Эндпоинты для курсов (Exchange Rates) ==========


@app.get(
    "/exchangeRates",
    response_model=List[ExchangeRateResponse],
    tags=["Exchange Rates"],
    summary="Получить список всех курсов",
)
def get_exchange_rates(db: Session = Depends(get_db)):
    """GET /exchangeRates — список всех курсов"""
    return crud.get_all_exchange_rates(db)


@app.get(
    "/exchangeRate/{pair}",
    response_model=ExchangeRateResponse,
    tags=["Exchange Rates"],
    summary="Получить курс по паре (например USDEUR)",
)
def get_exchange_rate(pair: str, db: Session = Depends(get_db)):
    """GET /exchangeRate/USDEUR — получить курс по паре"""
    if len(pair) != 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пара должна быть строкой из 6 символов (например, USDEUR)",
        )

    base_code = pair[:3]
    target_code = pair[3:]

    rate = crud.get_exchange_rate_by_pair(db, base_code, target_code)
    if not rate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Курс {base_code} → {target_code} не найден",
        )
    return rate


@app.post(
    "/exchangeRates",
    response_model=ExchangeRateResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Exchange Rates"],
    summary="Создать новый курс",
)
def create_exchange_rate(rate_data: ExchangeRateCreate, db: Session = Depends(get_db)):
    """POST /exchangeRates — создание курса"""
    try:
        return crud.create_exchange_rate(db, rate_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Курс {rate_data.base_currency_code}→"
                f"{rate_data.target_currency_code} уже существует"
            ),
        )


@app.patch(
    "/exchangeRate/{pair}",
    response_model=ExchangeRateResponse,
    tags=["Exchange Rates"],
    summary="Обновить курс по паре",
)
def update_exchange_rate(
    pair: str, update_data: ExchangeRateUpdate, db: Session = Depends(get_db)
):
    """PATCH /exchangeRate/USDEUR — обновить курс"""
    if len(pair) != 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пара должна быть строкой из 6 символов",
        )

    updated = crud.update_exchange_rate(db, pair, update_data.rate)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Курс {pair[:3]} → {pair[3:]} не найден",
        )
    return updated


# ========== Эндпоинт конвертации (главная бизнес-логика) ==========


@app.get(
    "/exchange",
    response_model=ExchangeResponse,
    tags=["Exchange"],
    summary="Конвертировать валюту",
)
def convert(
    from_code: str = Query(..., alias="from", min_length=3, max_length=3),
    to_code: str = Query(..., alias="to", min_length=3, max_length=3),
    amount: Decimal = Query(..., gt=Decimal("0")),
    db: Session = Depends(get_db),
):
    """GET /exchange?from=USD&to=EUR&amount=100 — конвертация"""
    from_code = from_code.upper()
    to_code = to_code.upper()

    try:
        converted_amount, method = calculator.convert_currency(
            db, from_code, to_code, amount
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    from_currency = crud.get_currency_by_code(db, from_code)
    to_currency = crud.get_currency_by_code(db, to_code)

    rate = (converted_amount / amount).quantize(Decimal("0.000001"))

    return ExchangeResponse(
        base_currency=from_currency,
        target_currency=to_currency,
        rate=rate,
        amount=amount,
        converted_amount=converted_amount,
    )


# Импортируем auth
from app.auth import verify_admin, verify_api_key

# ========== Защищённые эндпоинты (только для администратора) ==========

@app.post(
    "/admin/reset-rates",
    tags=["Admin"],
    summary="Сбросить все курсы (только администратор)"
)
def reset_all_rates(
    admin: str = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    from app.models import ExchangeRate

    count = db.query(ExchangeRate).delete()
    db.commit()

    return {
        "status": "success",
        "message": f"Удалено курсов: {count}",
        "admin": admin
    }


@app.get(
    "/admin/stats",
    tags=["Admin"],
    summary="Статистика системы (только администратор)"
)
def get_system_stats(
    admin: str = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    import os

    from app.models import Currency, ExchangeRate

    currencies_count = db.query(Currency).count()
    rates_count = db.query(ExchangeRate).count()

    db_size = 0
    if os.path.exists("currencies.db"):
        db_size = os.path.getsize("currencies.db") / 1024

    return {
        "currencies_count": currencies_count,
        "exchange_rates_count": rates_count,
        "database_size_kb": round(db_size, 2),
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }


@app.get(
    "/mobile/rates",
    tags=["Mobile"],
    summary="Список курсов для мобильного приложения (с API-ключом)"
)
def get_mobile_rates(
    api_key: str = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    rates = crud.get_all_exchange_rates(db)

    return [
        {
            "from": rate.base_currency.code,
            "to": rate.target_currency.code,
            "rate": str(rate.rate)
        }
        for rate in rates
    ]


@app.patch(
    "/admin/currency/{code}/deactivate",
    tags=["Admin"],
    summary="Деактивировать валюту (только администратор)"
)
def deactivate_currency(
    code: str,
    admin: str = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    from app.models import Currency

    currency = db.query(Currency).filter(Currency.code == code.upper()).first()
    if not currency:
        raise HTTPException(status_code=404, detail="Валюта не найдена")

    currency.is_active = 0
    db.commit()

    return {
        "status": "success",
        "message": f"Валюта {code.upper()} деактивирована",
        "admin": admin
    }


    @app.patch(
    "/admin/currency/{code}/activate",
    tags=["Admin"],
    summary="Активировать валюту (только администратор)"
)
def activate_currency(
    code: str,
    admin: str = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    from app.models import Currency

    currency = db.query(Currency).filter(Currency.code == code.upper()).first()
    if not currency:
        raise HTTPException(status_code=404, detail="Валюта не найдена")

    currency.is_active = 1
    db.commit()

    return {
        "status": "success",
        "message": f"Валюта {code.upper()} активирована",
        "admin": admin
    }