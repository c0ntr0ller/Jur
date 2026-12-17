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
# ============================================================================
# main.py — FastAPI-приложение
# ... (шапка как у вас) ...
# ============================================================================
import logging
from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import json

from db import get_connection
from settings import LOG_LEVEL, QUERY_GET_LS


logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)


class GetLsRequest(BaseModel):
    min_debt: Decimal | None = Field(
        None,
        title="Минимальная задолженность",
        description="Порог задолженности; если не передан — фильтр по задолженности не применяется",
        examples=[10000],
    )
    ls_str: str | None = Field(
        None,
        title="Список ЛС",
        description="Список ЛС через запятую; если передан — к результату фильтра по задолженности добавлется выборка по заданным в списке ЛС",
        examples=["1000123,2002456,3244789"],
    )

class GetPaysRequest(BaseModel):
    ls_str: str = Field(
        "",
        title="Список ЛС",
        description="Список ЛС через запятую; Обязательный",
        examples=["1000123,2002456,3244789"],
    )


app = FastAPI(
    title="Grad API",
    version="1.0.0",
    description=(
        "API для получения данных по ЛС и задолженности из Grad. "
        "Вызывается периодически сервисом для Юрист."
    ),
)


def _to_jsonable(value):
    if isinstance(value, Decimal):
        return float(value)
    return value


@app.post(
    "/get_ls",
    summary="Получить данные по ЛС с фильтром по задолженности или списку ЛС",
    description=(
        "Возвращает массив данных по всем ЛС, у которых сальдо больше "
        "`min_debt` или ЛС входит `ls_str`"
    ),
    responses={500: {"description": "Ошибка Firebird"}},
)
def get_ls(payload: GetLsRequest):
    min_debt = float(payload.min_debt) if payload.min_debt is not None else None
    ls_str = payload.ls_str if payload.ls_str else None

    params = [min_debt, ls_str]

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

    result = []
    for r in rows:
        raw = r[0]
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8")
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            result.extend(parsed)
        else:
            result.append(parsed)
    return result


@app.post(
    "/get_pays",
    summary="Получить данные по платежам и возвратам по переданному списку ЛС и времени последнего обмена по указанному ЛС",
    description=(
        "Возвращает массив платежей и возвратов по переданному списку ЛС и времени последнего обмена"
    ),
    responses={500: {"description": "Ошибка Firebird"}},
)
def get_pays(payload: GetPaysRequest):
    ls_str = payload.ls_str

    params = [ls_str]

    try:
        with get_connection() as conn:
            cur = conn.cursor()
            try:
                cur.execute(QUERY_GET_PAYS, params)
                rows = cur.fetchall()
            finally:
                cur.close()
    except Exception as e:
        logger.exception("Firebird error in /get_ls")
        raise HTTPException(status_code=500, detail=f"Firebird error: {e}") from e

    result = []
    for r in rows:
        raw = r[0]
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8")
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            result.extend(parsed)
        else:
            result.append(parsed)
    return result