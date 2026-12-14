# db.py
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