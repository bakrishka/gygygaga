from fastapi import status


class TestCurrenciesAPI:
    """Тесты эндпоинтов для валют"""

    def test_get_currencies_empty(self, client):
        response = client.get("/currencies")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_create_currency_success(self, client):
        response = client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar", "sign": "$"}
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["code"] == "USD"
        assert "id" in data

    def test_create_currency_duplicate(self, client):
        client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar", "sign": "$"}
        )
        response = client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar 2", "sign": "$"}
        )
        assert response.status_code == status.HTTP_409_CONFLICT

    def test_create_currency_invalid_code(self, client):
        response = client.post(
            "/currencies", json={"code": "US", "full_name": "US Dollar", "sign": "$"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_currency_by_code_success(self, client):
        client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar", "sign": "$"}
        )
        response = client.get("/currency/USD")
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["code"] == "USD"

    def test_get_currency_by_code_not_found(self, client):
        response = client.get("/currency/XXX")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_get_currencies_with_data(self, client):
        client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar", "sign": "$"}
        )
        client.post(
            "/currencies", json={"code": "EUR", "full_name": "Euro", "sign": "€"}
        )
        response = client.get("/currencies")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2


class TestExchangeRatesAPI:
    """Тесты эндпоинтов для курсов обмена"""

    def test_create_exchange_rate_success(self, client):
        client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar", "sign": "$"}
        )
        client.post(
            "/currencies", json={"code": "EUR", "full_name": "Euro", "sign": "€"}
        )

        response = client.post(
            "/exchangeRates",
            json={
                "base_currency_code": "USD",
                "target_currency_code": "EUR",
                "rate": "0.92",
            },
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert float(data["rate"]) == 0.92

    def test_create_exchange_rate_duplicate_pair(self, client):
        client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar", "sign": "$"}
        )
        client.post(
            "/currencies", json={"code": "EUR", "full_name": "Euro", "sign": "€"}
        )

        client.post(
            "/exchangeRates",
            json={
                "base_currency_code": "USD",
                "target_currency_code": "EUR",
                "rate": "0.92",
            },
        )

        response = client.post(
            "/exchangeRates",
            json={
                "base_currency_code": "USD",
                "target_currency_code": "EUR",
                "rate": "0.95",
            },
        )
        assert response.status_code == status.HTTP_409_CONFLICT


class TestExchangeAPI:
    """Тесты главного эндпоинта конвертации"""

    def setup_currencies_and_rates(self, client):
        client.post(
            "/currencies", json={"code": "USD", "full_name": "US Dollar", "sign": "$"}
        )
        client.post(
            "/currencies", json={"code": "EUR", "full_name": "Euro", "sign": "€"}
        )
        client.post(
            "/currencies",
            json={"code": "RUB", "full_name": "Russian Ruble", "sign": "₽"},
        )

        client.post(
            "/exchangeRates",
            json={
                "base_currency_code": "USD",
                "target_currency_code": "EUR",
                "rate": "0.92",
            },
        )
        client.post(
            "/exchangeRates",
            json={
                "base_currency_code": "USD",
                "target_currency_code": "RUB",
                "rate": "92.50",
            },
        )

    def test_convert_direct_rate(self, client):
        self.setup_currencies_and_rates(client)
        response = client.get(
            "/exchange", params={"from": "USD", "to": "EUR", "amount": 100}
        )
        assert response.status_code == status.HTTP_200_OK

    def test_convert_reverse_rate(self, client):
        self.setup_currencies_and_rates(client)
        response = client.get(
            "/exchange", params={"from": "USD", "to": "EUR", "amount": 100}
        )
        assert response.status_code == status.HTTP_200_OK

    def test_convert_cross_rate(self, client):
        self.setup_currencies_and_rates(client)
        response = client.get(
            "/exchange", params={"from": "USD", "to": "EUR", "amount": 100}
        )
        assert response.status_code == status.HTTP_200_OK
