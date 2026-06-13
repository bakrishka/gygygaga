#!/usr/bin/env python
"""
Скрипт для нагрузочного тестирования API.
Измеряет производительность эндпоинтов.
"""

import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Dict

import requests

BASE_URL = "http://127.0.0.1:8000"


def measure_response_time(
    endpoint: str, method: str = "GET", data: dict = None
) -> float:
    """Измеряет время одного запроса."""
    start_time = time.time()
    try:
        if method == "GET":
            requests.get(f"{BASE_URL}{endpoint}", timeout=10)
        elif method == "POST":
            requests.post(f"{BASE_URL}{endpoint}", json=data, timeout=10)
    except Exception as e:
        print(f"Ошибка при запросе {endpoint}: {e}")
        return 0.0
    return time.time() - start_time


def run_load_test(
    endpoint: str, requests_count: int = 100, concurrent: int = 10
) -> Dict:
    """Запускает нагрузочный тест."""
    print(
        f"\nТестирование {endpoint} ({requests_count} запросов, {concurrent} параллельно)..."
    )

    with ThreadPoolExecutor(max_workers=concurrent) as executor:
        times = list(
            executor.map(
                lambda _: measure_response_time(endpoint), range(requests_count)
            )
        )

    times = [t for t in times if t > 0]  # убираем неудачные запросы

    if not times:
        return {"endpoint": endpoint, "error": "Все запросы завершились ошибкой"}

    return {
        "endpoint": endpoint,
        "requests": len(times),
        "avg_time_ms": round(statistics.mean(times) * 1000, 2),
        "min_time_ms": round(min(times) * 1000, 2),
        "max_time_ms": round(max(times) * 1000, 2),
        "median_time_ms": round(statistics.median(times) * 1000, 2),
    }


if __name__ == "__main__":
    print("=== Нагрузочное тестирование Currency Exchange API ===\n")

    results = []

    # Тестируем основные эндпоинты
    results.append(run_load_test("/currencies", requests_count=200, concurrent=20))
    results.append(run_load_test("/exchangeRates", requests_count=100, concurrent=10))
    results.append(
        run_load_test(
            "/exchange?from=USD&to=EUR&amount=100", requests_count=150, concurrent=15
        )
    )

    print("\n=== Результаты ===")
    for r in results:
        if "error" in r:
            print(f"{r['endpoint']}: {r['error']}")
        else:
            print(f"{r['endpoint']}:")
            print(f"  Среднее: {r['avg_time_ms']} ms")
            print(f"  Мин/Макс: {r['min_time_ms']} / {r['max_time_ms']} ms")
            print(f"  Медиана:  {r['median_time_ms']} ms\n")
