# settings.py
import configparser
import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# ---------- .ini ----------

_INI_PATH = Path(__file__).resolve().parent / "api.ini"

config = configparser.ConfigParser(interpolation=None)
config.read(_INI_PATH, encoding="utf-8")

if "const" not in config or "queries" not in config:
    raise ValueError(
        f"Секции 'const' и 'queries' не найдены в {_INI_PATH}"
    )


def _require(section: str, key: str) -> str:
    value = config[section].get(key)
    if value is None:
        raise ValueError(f"Не задан параметр [{section}] {key} в {_INI_PATH}")
    return value.strip()


# Константы
FB_CHARSET = config["const"].get("FB_CHARSET", "UTF8").strip()

# SQL-запросы
QUERY_GET_LS = _require("queries", "query_get_ls")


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


settings = Settings()