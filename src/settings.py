# ============================================================================
# settings.py — загрузка конфигурации приложения
#
# Назначение:
#   Читает два источника настроек и сводит их в единый модуль:
#     1) api.ini  — константы и SQL-запросы (аналог ioo_dag.ini)
#     2) .env     — секреты подключения к Firebird (через pydantic-settings)
#
#   При старте проверяет наличие обязательных секций [const] и [queries],
#   а также обязательных ключей запросов — падает с понятной ошибкой,
#   если что-то забыли добавить.
#
# Экспортирует:
#   LOG_LEVEL     — уровень логирования (из [logging], по умолчанию INFO)
#   FB_CHARSET    — кодировка подключения (из [const])
#   QUERY_GET_LS  — SQL эндпоинта /get_ls (из [queries])
#   QUERY_GET_PAYS  — SQL эндпоинта /get_pays (из [queries])
#   settings      — объект с параметрами подключения к БД (из .env)
# ============================================================================
import configparser
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# ---------- .ini ----------

_INI_PATH = Path(__file__).resolve().parent / "api.ini"

config = configparser.ConfigParser(interpolation=None)
config.read(_INI_PATH, encoding="utf-8")

if "const" not in config or "queries" not in config:
    raise ValueError(f"Секции 'const' и 'queries' не найдены в {_INI_PATH}")


def _require(section: str, key: str) -> str:
    value = config[section].get(key)
    if value is None:
        raise ValueError(f"Не задан параметр [{section}] {key} в {_INI_PATH}")
    return value.strip()


# Логирование
LOG_LEVEL = config.get("logging", "level", fallback="INFO").strip()

# Константы
FB_CHARSET = config["const"].get("FB_CHARSET", "UTF8").strip()

# SQL-запросы
QUERY_GET_LS = _require("queries", "query_get_ls")

QUERY_GET_PAYS = _require("queries", "query_get_pays")


# ---------- .env ----------

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    fb_host: str = "localhost"
    fb_port: int = 3050
    fb_database: str
    fb_user: str = "SYSDBA"
    fb_password: str
    fb_role: str | None = None

settings = Settings()