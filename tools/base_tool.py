"""
TDX API 基底工具 — HTTP GET/POST 請求、OAuth2 Token 管理、OData 參數、重試邏輯

認證：OAuth2 Client Credentials → Bearer Token（在 config/settings.py 管理）
大部分 API 為 GET，支援 OData 查詢參數。少數 POST（路段編碼批量查詢、GraphQL）。
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import time

import requests

from config.settings import get_headers, get_url


def _is_set(value):
    """判斷 tool 參數是否有實際值（排除 pydantic FieldInfo 預設物件）。"""
    return isinstance(value, (str, int, float, bool)) and value != ""


def _retry_request(request_fn, retries=3):
    """帶重試的 HTTP 請求執行器"""
    for attempt in range(retries):
        try:
            response = request_fn()
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as exc:
            status = exc.response.status_code if exc.response else 0
            if status < 500 or attempt == retries - 1:
                return {"error": str(exc), "code": status}
            time.sleep(2 ** attempt)
        except requests.exceptions.RequestException as exc:
            if attempt == retries - 1:
                return {"error": str(exc), "code": 0}
            time.sleep(2 ** attempt)
    return {"error": "Max retries exceeded", "code": 0}


def api_get(path, service="basic", params=None, top=None, skip=None,
            select=None, filter_expr=None, orderby=None):
    """GET TDX API with Bearer Token auth and OData query params.

    Args:
        path: API 路徑（e.g. "/v2/Bus/Route/City/Taipei"）
        service: 服務層級（basic / advanced / premium / historical / tourism / cwa / maas）
        params: 額外 query params dict
        top: $top — 限制回傳筆數
        skip: $skip — 跳過前 N 筆
        select: $select — 挑選回傳欄位（逗號分隔）
        filter_expr: $filter — OData 過濾條件
        orderby: $orderby — 排序
    """
    try:
        url = get_url(path, service)
        headers = get_headers()
    except (ValueError, RuntimeError) as exc:
        return {"error": str(exc), "code": 400}

    query = {"$format": "JSON"}
    if _is_set(top):
        query["$top"] = top
    if _is_set(skip):
        query["$skip"] = skip
    if _is_set(select):
        query["$select"] = select
    if _is_set(filter_expr):
        query["$filter"] = filter_expr
    if _is_set(orderby):
        query["$orderby"] = orderby
    if params:
        query.update(params)

    return _retry_request(
        lambda: requests.get(url, params=query, headers=headers, timeout=60)
    )


def api_post(path, payload, service="basic", retries=1):
    """POST TDX API with Bearer Token auth.

    Args:
        path: API 路徑（e.g. "/v2/Road/Link/LinkID"）
        payload: POST body（dict or list）
        service: 服務層級
        retries: 重試次數（POST 預設不重試）
    """
    try:
        url = get_url(path, service)
        headers = get_headers()
    except (ValueError, RuntimeError) as exc:
        return {"error": str(exc), "code": 400}

    headers["Content-Type"] = "application/json"

    return _retry_request(
        lambda: requests.post(url, json=payload, headers=headers, timeout=60),
        retries=retries,
    )


def api_graphql(query_str, service="cwa"):
    """POST GraphQL query to TDX API (e.g. CWA 氣象鏈結).

    Args:
        query_str: GraphQL query string
        service: 服務層級（預設 cwa）
    """
    try:
        url = get_url("/graphql", service)
        headers = get_headers()
    except (ValueError, RuntimeError) as exc:
        return {"error": str(exc), "code": 400}

    headers["Content-Type"] = "application/json"

    return _retry_request(
        lambda: requests.post(url, json={"query": query_str}, headers=headers, timeout=60),
        retries=3,
    )
