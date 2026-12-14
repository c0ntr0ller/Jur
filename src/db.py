# ============================================================================
# db.py — подключение к Firebird
#
# Назначение:
#   Формирует конфиг fbfast.FirebirdConfig из settings и предоставляет
#   асинхронный контекстный менеджер fb_pool() для инициализации и
#   корректного закрытия пула соединений в lifespan FastAPI.
#
# Использование:
#   from db import fb_pool
#   app = FastAPI(lifespan=fb_pool)
# ============================================================================
from contextlib import asynccontextmanager

import fbfast

from settings import FB_CHARSET, settings


def build_fb_config() -> fbfast.FirebirdConfig:
    return fbfast.FirebirdConfig(
        host=settings.fb_host,
        port=settings.fb_port,
        database=settings.fb_database,
        user=settings.fb_user,
        password=settings.fb_password,
        charset=FB_CHARSET,
    )


@asynccontextmanager
async def fb_pool():
    await fbfast.init_pool_async(build_fb_config(), name="default")
    try:
        yield
    finally:
        await fbfast.close_pool_async()