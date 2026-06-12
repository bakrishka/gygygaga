"""
Модуль для конвертации валют (изолированная бизнес-логика).
Содержит 3 сценария расчёта курса:
1. Прямой курс
2. Обратный курс
3. Кросс-курс через USD
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from app.crud import get_currency_by_code, get_exchange_rate_by_pair
from app.models import Currency


def _get_usd_rate(db: Session, currency_code: str) -> Optional[Decimal]:
    if currency_code == "USD":
        return Decimal('1')

    rate_direct = get_exchange_rate_by_pair(db, "USD", currency_code)
    if rate_direct:
        return rate_direct.rate

    rate_reverse = get_exchange_rate_by_pair(db, currency_code, "USD")
    if rate_reverse:
        return Decimal('1') / rate_reverse.rate

    return None


def convert_currency(
    db: Session,
    from_code: str,
    to_code: str,
    amount: Decimal
) -> Tuple[Optional[Decimal], str]:
    if amount <= 0:
        raise ValueError("Сумма должна быть положительной")

    from_currency = get_currency_by_code(db, from_code)
    to_currency = get_currency_by_code(db, to_code)

    if not from_currency:
        raise ValueError(f"Валюта {from_code} не найдена")
    if not to_currency:
        raise ValueError(f"Валюта {to_code} не найдена")

    if from_code == to_code:
        return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), "same_currency"

    rate = None
    method = ""

    # Сценарий 1: Прямой курс
    direct_rate = get_exchange_rate_by_pair(db, from_code, to_code)
    if direct_rate:
        rate = direct_rate.rate
        method = "direct"

    # Сценарий 2: Обратный курс
    if rate is None:
        reverse_rate = get_exchange_rate_by_pair(db, to_code, from_code)
        if reverse_rate:
            rate = Decimal('1') / reverse_rate.rate
            method = "reverse"

    # Сценарий 3: Кросс-курс через USD
    if rate is None:
        from_to_usd = get_exchange_rate_by_pair(db, from_code, "USD")
        usd_to_to = get_exchange_rate_by_pair(db, "USD", to_code)

        if not from_to_usd:
            usd_to_from = get_exchange_rate_by_pair(db, "USD", from_code)
            if usd_to_from:
                from_to_usd = Decimal('1') / usd_to_from.rate

        if not usd_to_to:
            to_to_usd = get_exchange_rate_by_pair(db, to_code, "USD")
            if to_to_usd:
                usd_to_to = Decimal('1') / to_to_usd.rate

        if from_to_usd and usd_to_to:
            rate = usd_to_to / from_to_usd
            method = "cross_usd"

    if rate is None:
        raise ValueError(
            f"Курс {from_code} → {to_code} не найден "
            f"(ни прямой, ни обратный, ни через USD)"
        )

    converted = amount * rate
    converted = converted.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return converted, method


def get_cross_rate_via_usd(db: Session, from_code: str, to_code: str) -> Optional[Decimal]:
    try:
        converted, _ = convert_currency(db, from_code, to_code, Decimal('1'))
        return converted
    except ValueError:
        return None