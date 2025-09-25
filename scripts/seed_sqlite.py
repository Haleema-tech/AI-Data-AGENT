from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
from typing import List, Tuple

from sqlalchemy.ext.asyncio import create_async_engine


async def seed(db_url: str) -> None:
    engine = create_async_engine(db_url, future=True)
    async with engine.begin() as conn:
        # Create demo tables
        await conn.exec_driver_sql(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                order_date TEXT,
                category TEXT,
                amount REAL
            );
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT,
                email TEXT,
                joined_at TEXT,
                segment TEXT
            );
            """
        )

        # Seed data if empty
        res = await conn.exec_driver_sql("SELECT COUNT(1) FROM orders")
        count = res.scalar() or 0
        if count == 0:
            base = datetime(2024, 1, 1)
            rows: List[Tuple[str, str, float]] = []
            categories = ["A", "B", "C ", "A", "B"]
            for i in range(365):
                d = base + timedelta(days=i)
                for c in categories:
                    amt = float((i % 30) * 100 + (hash(c) % 50))
                    rows.append((d.strftime("%Y-%m-%d"), c, amt))
            await conn.exec_driver_sql("INSERT INTO orders (order_date, category, amount) VALUES (?, ?, ?)", rows)

        res = await conn.exec_driver_sql("SELECT COUNT(1) FROM customers")
        count = res.scalar() or 0
        if count == 0:
            rows2 = [
                ("Alice ", "alice@example.com", "2024-01-05", "pro"),
                ("Bob", "bob@example.com", "2024-02-10", "free"),
                ("Cara", "cara@example.com", "2024-03-22", "pro"),
            ]
            await conn.exec_driver_sql(
                "INSERT INTO customers (name, email, joined_at, segment) VALUES (?, ?, ?, ?)",
                rows2,
            )

    await engine.dispose()


if __name__ == "__main__":
    import os

    url = os.getenv("DB_URL", "sqlite+aiosqlite:///./data/demo.db")
    asyncio.run(seed(url))


