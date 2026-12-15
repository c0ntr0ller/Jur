# ============================================================================
# main.py — FastAPI-приложение
#
# Назначение:
#   Точка входа API. Один эндпоинт:
#
#     POST /get_ls
#       Тело: {"ls_str": "123,456", "min_debt": 0, "pls_only": false}
#       Ответ: JSON-массив объектов {id, g_licschet, saldo, debt_depth, detail}
#
#   Эндпоинт объявлен как def (не async), т.к. firebird-driver синхронный.
#   FastAPI автоматически запускает def-эндпоинты в пуле потоков.
#
#   SQL-запрос и константы берутся из settings.py (api.ini + .env).
#   Десятичные значения (Decimal) приводятся к float при отдаче в JSON.
#
# Запуск (без контейнера):
#   uvicorn main:app --host 0.0.0.0 --port 8000
# ============================================================================
import logging
from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from db import get_connection
from settings import LOG_LEVEL, QUERY_GET_LS, QUERY_GET_LSALL


logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)


class GetAllLsRequest(BaseModel):
    ls_str: str = Field("", description="Список ЛС через запятую; пусто — без обязательных ЛС")
    min_debt: Decimal = Field(Decimal("0"), description="Минимальная задолженность")

class GetLsRequest(BaseModel):
    ls_str: str = Field(..., description="Список обязательных ЛС через запятую;")


app = FastAPI(title="Grad API")


def _to_jsonable(value):
    if isinstance(value, Decimal):
        return float(value)
    return value


@app.post("/get_lsall")
def get_lsall(payload: GetAllLsRequest):
    # Порядок параметров = порядок первого вхождения в SQL:
    # :pmin_debt -> :ls_str
    params = [
        float(payload.min_debt),
        payload.ls_str,
    ]

    try:
        with get_connection() as conn:
            cur = conn.cursor()
            try:
                cur.execute(QUERY_GET_LSALL, params)
                rows = cur.fetchall()
            finally:
                cur.close()
    except Exception as e:
        logger.exception("Firebird error in /get_ls")
        raise HTTPException(status_code=500, detail=f"Firebird error: {e}") from e

    return [
        {
            "id": r[0],
            "ls": r[1],
            "saldo": _to_jsonable(r[2]),
            "peni": _to_jsonable(r[3]),
            "debt_depth": _to_jsonable(r[4]),
            "detail": r[5],
        }
        for r in rows
    ]


@app.post("/get_ls")
def get_ls(payload: GetLsRequest):
    # Порядок параметров = порядок первого вхождения в SQL:
    # :pmin_debt -> :ls_str
    params = [
        payload.ls_str,
    ]

    try:
        with get_connection() as conn:
            cur = conn.cursor()
            try:
                cur.execute(QUERY_GET_LS, params)
                rows = cur.fetchall()
            finally:
                cur.close()
    except Exception as e:
        logger.exception("Firebird error in /get_ls")
        raise HTTPException(status_code=500, detail=f"Firebird error: {e}") from e

    return [
        {
            "id": r[0],
            "ls": r[1],
            "saldo": _to_jsonable(r[2]),
            "peni": _to_jsonable(r[3]),
            "debt_depth": _to_jsonable(r[4]),
            "detail": r[5],
        }
        for r in rows
    ]