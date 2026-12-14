# ============================================================================
# main.py — FastAPI-приложение
#
# Назначение:
#   Точка входа API. Поднимает пул соединений с Firebird (через db.fb_pool)
#   и описывает эндпоинты. Сейчас реализован один эндпоинт:
#
#     POST /get_ls
#       Тело: {"ls_str": "123,456", "min_debt": 0, "pls_only": false}
#       Ответ: JSON-массив объектов {id, g_licschet, saldo, debt_depth, detail}
#
#   SQL-запрос и константы берутся из settings.py (api.ini + .env).
#   Десятичные значения (Decimal) приводятся к float при отдаче в JSON.
#
# Запуск (без контейнера):
#   uvicorn main:app --host 0.0.0.0 --port 8000
# ============================================================================

from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import fbfast

from db import fb_pool
from settings import QUERY_GET_LS


class GetLsRequest(BaseModel):
    ls_str: str = Field(..., min_length=1, description="Список ЛС через запятую")
    min_debt: Decimal = Field(Decimal("0"), description="Минимальная задолженность")
    pls_only: bool = Field(False, description="Выбирать только по ls_str")


app = FastAPI(lifespan=fb_pool)


def _to_jsonable(value):
    if isinstance(value, Decimal):
        return float(value)
    return value


@app.post("/get_ls")
async def get_ls(payload: GetLsRequest):
    # Порядок параметров = порядок первого вхождения в SQL:
    # :pls_only -> :pmin_debt -> :ls_str
    params = [
        1 if payload.pls_only else 0,
        float(payload.min_debt),
        payload.ls_str,
    ]

    try:
        rows = await fbfast.fetch_all_async(QUERY_GET_LS, params)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Firebird error: {e}") from e

    return [
        {
            "id": r[0],
            "g_licschet": r[1],
            "saldo": _to_jsonable(r[2]),
            "debt_depth": _to_jsonable(r[3]),
            "detail": r[4],
        }
        for r in rows
    ]