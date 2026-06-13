"""
CRUD операции для работы с валютами и курсами.
"""

from sqlalchemy.orm import Session

from app.models import Currency, ExchangeRate
from app.schemas import CurrencyCreate, ExchangeRateCreate

# ========== Валюты ==========


def get_all_currencies(db: Session):
    """Получить все активные валюты"""
    return db.query(Currency).filter(Currency.is_active == 1).all()


def get_currency_by_code(db: Session, code: str):
    """Получить валюту по коду (только активную)"""
    return (
        db.query(Currency)
        .filter(Currency.code == code.upper(), Currency.is_active == 1)
        .first()
    )


def create_currency(db: Session, currency: CurrencyCreate):
    """Создать новую валюту (по умолчанию активна)"""
    db_currency = Currency(
        code=currency.code.upper(),
        full_name=currency.full_name,
        sign=currency.sign,
        is_active=1,
    )
    db.add(db_currency)
    db.commit()
    db.refresh(db_currency)
    return db_currency


# ========== Курсы ==========


def get_all_exchange_rates(db: Session):
    """Получить все курсы"""
    return db.query(ExchangeRate).all()


def get_exchange_rate_by_pair(db: Session, base_code: str, target_code: str):
    """Получить курс по паре валют"""
    return (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.base_currency.has(code=base_code.upper()),
            ExchangeRate.target_currency.has(code=target_code.upper()),
        )
        .first()
    )


def create_exchange_rate(db: Session, rate_data: ExchangeRateCreate):
    """Создать новый курс"""
    

    base_currency = get_currency_by_code(db, rate_data.base_currency_code)
    target_currency = get_currency_by_code(db, rate_data.target_currency_code)

    if not base_currency:
        raise ValueError(f"Валюта {rate_data.base_currency_code} не найдена")
    if not target_currency:
        raise ValueError(f"Валюта {rate_data.target_currency_code} не найдена")

    db_rate = ExchangeRate(
        base_currency_id=base_currency.id,
        target_currency_id=target_currency.id,
        rate=rate_data.rate,
    )
    db.add(db_rate)
    db.commit()
    db.refresh(db_rate)
    return db_rate


def update_exchange_rate(db: Session, pair: str, new_rate: float):
    """Обновить курс по паре"""
    base_code = pair[:3]
    target_code = pair[3:]

    rate = get_exchange_rate_by_pair(db, base_code, target_code)
    if not rate:
        return None

    rate.rate = new_rate
    db.commit()
    db.refresh(rate)
    return rate
