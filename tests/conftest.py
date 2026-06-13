import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Создаёт таблицы перед каждым тестом"""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    with engine.begin() as conn:
        # Таблица валют
        conn.execute(
            text(
                """
            CREATE TABLE currencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code VARCHAR(3) UNIQUE NOT NULL,
                full_name VARCHAR(100) NOT NULL,
                sign VARCHAR(10)
            )
        """
            )
        )

        # Таблица курсов (с base_currency_id / target_currency_id)
        conn.execute(
            text(
                """
            CREATE TABLE exchange_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                base_currency_id INTEGER NOT NULL,
                target_currency_id INTEGER NOT NULL,
                rate DECIMAL(18, 8) NOT NULL,
                FOREIGN KEY (base_currency_id) REFERENCES currencies(id),
                FOREIGN KEY (target_currency_id) REFERENCES currencies(id),
                UNIQUE (base_currency_id, target_currency_id)
            )
        """
            )
        )

    import app.database as db_module

    db_module.engine = engine

    yield


@pytest.fixture(scope="function")
def client(setup_database):
    """Тестовый клиент"""
    from app.database import engine

    def override_get_db():
        TestingSessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=engine
        )
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
