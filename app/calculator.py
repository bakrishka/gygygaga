from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from app.crud import get_currency_by_code, get_exchange_rate_by_pair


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

    if from_code.upper() == to_code.upper():
        converted = amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return converted, "same_currency"

    rate = None
    method = ""

    # === Сценарий 1: Прямой курс ===
    direct = get_exchange_rate_by_pair(db, from_code, to_code)
    if direct:
        rate = direct.rate
        method = "direct"

    # === Сценарий 2: Обратный курс ===
    if rate is None:
        reverse = get_exchange_rate_by_pair(db, to_code, from_code)
        if reverse:
            rate = Decimal("1") / reverse.rate
            method = "reverse"

    # === Сценарий 3: Кросс-курс через USD ===
    if rate is None:
        from_usd_obj = get_exchange_rate_by_pair(db, from_code, "USD")
        usd_to_obj = get_exchange_rate_by_pair(db, "USD", to_code)

        from_usd = from_usd_obj.rate if from_usd_obj else None
        usd_to = usd_to_obj.rate if usd_to_obj else None

        if not from_usd:
            usd_from_obj = get_exchange_rate_by_pair(db, "USD", from_code)
            if usd_from_obj:
                from_usd = Decimal("1") / usd_from_obj.rate

        if not usd_to:
            to_usd_obj = get_exchange_rate_by_pair(db, to_code, "USD")
            if to_usd_obj:
                usd_to = Decimal("1") / to_usd_obj.rate

        if from_usd and usd_to:
            rate = usd_to * from_usd
            method = "cross_usd"

    if rate is None:
        raise ValueError(
            f"Курс {from_code} → {to_code} не найден "
            f"(ни прямой, ни обратный, ни через USD)"
        )

    converted = amount * rate
    converted = converted.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return converted, method


def get_cross_rate_via_usd(db: Session, from_code: str, to_code: str) -> Optional[Decimal]:
    try:
        converted, _ = convert_currency(db, from_code, to_code, Decimal("1"))
        return converted
    except ValueError:
        return None