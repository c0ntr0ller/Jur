# ============================================================================
# db.py — подключение к Firebird (firebird-driver)
#
# Назначение:
#   Предоставляет синхронное подключение к Firebird через контекстный
#   менеджер get_connection(). firebird-driver синхронный, поэтому
#   эндпоинты в main.py объявлены как def — FastAPI автоматически
#   выполняет их в пуле потоков, не блокируя event loop.
#
#   Соединение создаётся на каждый запрос: API вызывается периодически
#   (пакетное обновление), накладные расходы на подключение незаметны,
#   зато нет риска «мёртвого» долгоживущего соединения после простоя.
#
# Использование:
#   from db import get_connection
#   with get_connection() as conn:
#       cur = conn.cursor()
#       ...
# ============================================================================
from contextlib import contextmanager
from firebird.driver import connect
from settings import FB_CHARSET, settings


@contextmanager
def get_connection():
    # Формируем DSN: host/port:database
    dsn = f"{settings.fb_host}/{settings.fb_port}:{settings.fb_database}"

    conn = connect(
        dsn,  # позиционный параметр database (DSN)
        user=settings.fb_user,
        password=settings.fb_password,
        charset=FB_CHARSET,
        role=settings.fb_role,  # None, если не задана — драйвер не будет передавать роль
    )
    try:
        yield conn
    finally:
        conn.close()