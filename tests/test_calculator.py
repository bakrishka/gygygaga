"""
Модульные тесты для калькулятора конвертации валют.
Проверяем все 3 сценария расчёта курса.
"""

from decimal import Decimal

import pytest

from app import calculator, crud
from app.schemas import ExchangeRateCreate


class TestCalculatorDirectRate:
    """Тесты прямого курса"""

    def test_direct_rate_conversion(self, db_session, sample_currencies):
        """Прямой курс: USD → EUR = 0.92"""
        crud.create_exchange_rate(
            db_session,
            ExchangeRateCreate(
                base_currency_code="USD",
                target_currency_code="EUR",
                rate=Decimal("0.92"),
            ),
        )

        result, method = calculator.convert_currency(
            db_session, "USD", "EUR", Decimal("100")
        )

        assert result == Decimal("92.00")
        assert method == "direct"


class TestCalculatorReverseRate:
    """Тесты обратного курса"""

    def test_reverse_rate_conversion(self, db_session, sample_currencies):
        """Обратный курс: EUR → USD (когда есть только USD → EUR)"""
        crud.create_exchange_rate(
            db_session,
            ExchangeRateCreate(
                base_currency_code="USD",
                target_currency_code="EUR",
                rate=Decimal("0.92"),
            ),
        )

        result, method = calculator.convert_currency(
            db_session, "EUR", "USD", Decimal("100")
        )

        assert result == Decimal("108.70")
        assert method == "reverse"


class TestCalculatorCrossRate:
    """Тесты кросс-курса через USD"""

    def test_cross_rate_via_usd(self, db_session, sample_currencies):
        """Кросс-курс: EUR → RUB через USD"""
        crud.create_exchange_rate(
            db_session,
            ExchangeRateCreate(
                base_currency_code="USD",
                target_currency_code="EUR",
                rate=Decimal("0.92"),
            ),
        )
        crud.create_exchange_rate(
            db_session,
            ExchangeRateCreate(
                base_currency_code="USD",
                target_currency_code="RUB",
                rate=Decimal("92.50"),
            ),
        )

        result, method = calculator.convert_currency(
            db_session, "EUR", "RUB", Decimal("100")
        )

        assert result == Decimal("10054.35")
        assert method == "cross_usd"


class TestCalculatorEdgeCases:
    """Пограничные случаи"""

    def test_negative_amount(self, db_session, sample_currencies):
        with pytest.raises(ValueError) as exc:
            calculator.convert_currency(db_session, "USD", "EUR", Decimal("-100"))
        assert "положительной" in str(exc.value)

    def test_same_currency(self, db_session, sample_currencies):
        result, method = calculator.convert_currency(
            db_session, "USD", "USD", Decimal("100")
        )
        assert result == Decimal("100.00")
        assert method == "same_currency"
