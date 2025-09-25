"""Database connection and engine configuration.

Environment variables:
- DB_URL: SQLAlchemy URL (default: sqlite+aiosqlite:///./data/demo.db)
- DB_ECHO: '1' to enable SQL echo
- DB_POOL_SIZE: int (ignored for SQLite)
- DB_MAX_OVERFLOW: int (ignored for SQLite)
- DB_POOL_TIMEOUT: seconds

This module exposes a single async engine via get_engine() and a dependency
for FastAPI routes to acquire an async connection.
"""

from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager
from typing import AsyncIterator, Optional

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncConnection, create_async_engine
from sqlalchemy.pool import NullPool

DEFAULT_SQLITE_URL = "sqlite+aiosqlite:///./data/demo.db"

_engine: Optional[AsyncEngine] = None


def _create_engine() -> AsyncEngine:
    db_url = os.getenv("DB_URL", DEFAULT_SQLITE_URL)
    echo = os.getenv("DB_ECHO", "0") == "1"

    # SQLite should not use pooling in many cases with aiosqlite; use NullPool
    if db_url.startswith("sqlite+"):
        engine = create_async_engine(db_url, echo=echo, poolclass=NullPool, future=True)
    else:
        pool_size = int(os.getenv("DB_POOL_SIZE", "5"))
        max_overflow = int(os.getenv("DB_MAX_OVERFLOW", "10"))
        pool_timeout = int(os.getenv("DB_POOL_TIMEOUT", "30"))
        engine = create_async_engine(
            db_url,
            echo=echo,
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_timeout=pool_timeout,
            future=True,
        )
    return engine


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        _engine = _create_engine()
    return _engine


@asynccontextmanager
async def get_connection() -> AsyncIterator[AsyncConnection]:
    engine = get_engine()
    conn = await engine.connect()
    try:
        yield conn
    finally:
        await conn.close()


async def init_sqlite_demo_db() -> None:
    """Ensure demo SQLite directory exists and run optional seed script.

    This is a best-effort initializer; failures are logged but non-fatal.
    """
    db_url = os.getenv("DB_URL", DEFAULT_SQLITE_URL)
    if not db_url.startswith("sqlite+"):
        return

    # Create data directory
    os.makedirs("data", exist_ok=True)

    # Optionally run seed script if file does not exist or SEED_SQLITE=1
    seed_flag = os.getenv("SEED_SQLITE", "1") == "1"
    if not seed_flag:
        return

    # Run the synchronous seed script using a subprocess-like approach
    # but import directly to keep dependencies simple.
    try:
        from scripts.seed_sqlite import seed

        await seed(db_url)
    except Exception as exc:  # noqa: BLE001
        # Lazy import logging to avoid circular deps
        import logging

        logging.getLogger(__name__).warning("SQLite seed skipped: %s", exc)


def run_async(coro):
    """Run an async function when no loop is running (e.g., module scripts)."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        asyncio.run(coro)
    else:
        # If already in a loop (e.g., FastAPI startup), schedule task
        loop.create_task(coro)


