"""
TDX 公共運輸 — 公車工具模組

涵蓋：
- v2 CityBus / InterCityBus（市區公車 / 公路客運）基礎服務 (1-23)
- v3 DRTS 需求反應式運輸 (24-38)
- v3 Shuttle Hospital 醫院接駁車 (39-44)
- v3 CityBus extras 附屬路線、場站等 (45-49)
- v2 Advanced 進階查詢（依業者/站位/附近/異動檔）(50-53)

共 53 個工具
"""

from typing import Optional

from pydantic import Field
from mcp.types import ToolAnnotations

from app import mcp
from tools.base_tool import api_get


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _build_bus_path(
    resource: str,
    city: str | None = None,
    route_name: str | None = None,
    operator_no: str | None = None,
    station_id: str | None = None,
    near_by: str | None = None,
    route_id: str | None = None,
    prefix: str = "/v2/Bus",
) -> tuple[str, dict]:
    """Build TDX Bus API path with dynamic filter segments.

    Priority: near_by > station_id > operator_no > route_name > route_id > base.
    Returns (path, extra_params).
    """
    params: dict = {}

    # NearBy overrides everything — always at /{prefix}/{resource}/City/{city}/NearBy
    if near_by:
        parts = [p.strip() for p in near_by.split(",")]
        lat, lon = parts[0], parts[1]
        dist = parts[2] if len(parts) > 2 else "500"
        params["$spatialFilter"] = f"nearby({lat},{lon},{dist})"
        if city:
            return f"{prefix}/{resource}/City/{city}/NearBy", params
        return f"{prefix}/{resource}/NearBy", params

    # Base: City or InterCity
    base = f"{prefix}/{resource}/City/{city}" if city else f"{prefix}/{resource}/InterCity"

    if station_id:
        return f"{base}/PassThrough/Station/{station_id}", params
    if operator_no:
        return f"{base}/OperatorNo/{operator_no}", params
    if route_name:
        return f"{base}/{route_name}", params
    if route_id:
        return f"{base}/{route_id}", params
    return base, params


def _call(
    resource: str,
    *,
    city: str | None = None,
    route_name: str | None = None,
    operator_no: str | None = None,
    station_id: str | None = None,
    near_by: str | None = None,
    route_id: str | None = None,
    prefix: str = "/v2/Bus",
    service: str = "basic",
    top: int | None = None,
    skip: int | None = None,
    select: str | None = None,
    filter_expr: str | None = None,
    orderby: str | None = None,
) -> dict:
    """Shortcut: build path + call api_get."""
    path, params = _build_bus_path(
        resource, city=city, route_name=route_name, operator_no=operator_no,
        station_id=station_id, near_by=near_by, route_id=route_id, prefix=prefix,
    )
    return api_get(
        path, service=service, params=params or None,
        top=top, skip=skip, select=select,
        filter_expr=filter_expr, orderby=orderby,
    )


# ===========================================================================
# v2 CityBus / InterCityBus — 基礎服務 (tools 1-23)
# ===========================================================================

# ---- 1. get_bus_route --------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_route(
    city: Optional[str] = Field(default=None, description="縣市代碼 (e.g. Taipei, Taichung)。不填則查公路客運 InterCity"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    station_id: Optional[str] = Field(default=None, description="站位ID，經過站位篩選（進階服務）"),
    near_by: Optional[str] = Field(default=None, description="附近查詢，格式: lat,lon,distance_m (e.g. 25.0330,121.5654,500)（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級 (basic/historical)。使用業者/站位/附近篩選時需 advanced"),
) -> dict:
    """取得公車路線資料。市區公車填city，公路客運不填city。支援按路線名/業者/站位/附近篩選。"""
    return _call(
        "Route", city=city, route_name=route_name, operator_no=operator_no,
        station_id=station_id, near_by=near_by, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 2. get_bus_stop ---------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_stop(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    station_id: Optional[str] = Field(default=None, description="站位ID（進階服務）"),
    near_by: Optional[str] = Field(default=None, description="附近查詢 lat,lon,distance_m（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級 (basic/advanced/historical)"),
) -> dict:
    """取得公車站牌資料。"""
    return _call(
        "Stop", city=city, operator_no=operator_no, station_id=station_id,
        near_by=near_by, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 3. get_bus_station ------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_station(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    near_by: Optional[str] = Field(default=None, description="附近查詢 lat,lon,distance_m（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級 (basic/advanced/historical)"),
) -> dict:
    """取得公車站位資料。"""
    return _call(
        "Station", city=city, operator_no=operator_no, near_by=near_by,
        service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 4. get_bus_station_group ------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_station_group(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車組站位資料。將鄰近站牌歸為同一組站位。"""
    return _call(
        "StationGroup", city=city, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 5. get_bus_stop_of_route ------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_stop_of_route(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    station_id: Optional[str] = Field(default=None, description="站位ID（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級 (basic/advanced/historical)"),
) -> dict:
    """取得公車路線站序資料。含每條路線的站牌順序。"""
    return _call(
        "StopOfRoute", city=city, route_name=route_name,
        operator_no=operator_no, station_id=station_id, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 6. get_bus_display_stop_of_route ----------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_display_stop_of_route(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車顯示用路線站序資料。適合前端顯示用途。"""
    return _call(
        "DisplayStopOfRoute", city=city, route_name=route_name, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 7. get_bus_schedule -----------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_schedule(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    station_id: Optional[str] = Field(default=None, description="站位ID（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級 (basic/advanced/historical)"),
) -> dict:
    """取得公車班表資料。含發車時刻與班次頻率。"""
    return _call(
        "Schedule", city=city, route_name=route_name,
        operator_no=operator_no, station_id=station_id, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 8. get_bus_daily_timetable ----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_daily_timetable(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車每日時刻表。"""
    return _call(
        "DailyTimeTable", city=city, route_name=route_name, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 9. get_bus_daily_stop_timetable -----------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_daily_stop_timetable(
    city: str = Field(description="縣市代碼（此端點僅支援市區公車，必填）"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車每日站別時刻表。僅市區公車（無公路客運端點）。"""
    path = f"/v2/Bus/DailyStopTimeTable/City/{city}"
    if route_name:
        path = f"{path}/{route_name}"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 10. get_bus_realtime_by_frequency ---------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_realtime_by_frequency(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    station_id: Optional[str] = Field(default=None, description="站位ID（進階服務）"),
    near_by: Optional[str] = Field(default=None, description="附近查詢 lat,lon,distance_m（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車動態定時資料(A1)。含公車目前位置與速度。"""
    return _call(
        "RealTimeByFrequency", city=city, route_name=route_name,
        operator_no=operator_no, station_id=station_id, near_by=near_by,
        service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 11. get_bus_realtime_near_stop ------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_realtime_near_stop(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    station_id: Optional[str] = Field(default=None, description="站位ID（進階服務）"),
    near_by: Optional[str] = Field(default=None, description="附近查詢 lat,lon,distance_m（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車動態定點資料(A2)。含公車到離站狀態。"""
    return _call(
        "RealTimeNearStop", city=city, route_name=route_name,
        operator_no=operator_no, station_id=station_id, near_by=near_by,
        service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 12. get_bus_estimated_time ----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_estimated_time(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    station_id: Optional[str] = Field(default=None, description="站位ID（進階服務）"),
    near_by: Optional[str] = Field(default=None, description="附近查詢 lat,lon,distance_m（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車預估到站時間(ETA)。"""
    return _call(
        "EstimatedTimeOfArrival", city=city, route_name=route_name,
        station_id=station_id, near_by=near_by, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 13. get_bus_shape -------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_shape(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    station_id: Optional[str] = Field(default=None, description="站位ID（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車路線線型(GeoJSON)。"""
    return _call(
        "Shape", city=city, route_name=route_name,
        operator_no=operator_no, station_id=station_id, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 14. get_bus_route_fare -------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_route_fare(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    operator_no: Optional[str] = Field(default=None, description="營運業者編號（進階服務）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車票價資料。"""
    return _call(
        "RouteFare", city=city, route_name=route_name,
        operator_no=operator_no, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 15. get_bus_route_network -----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_route_network(
    city: str = Field(description="縣市代碼（此端點僅支援市區公車，必填）"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車路線網路拓樸資料。僅市區公車。"""
    path = f"/v2/Bus/RouteNetwork/City/{city}"
    if route_name:
        path = f"{path}/{route_name}"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 16. get_bus_route_tpass -------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_route_tpass(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車TPASS通勤月票適用路線資料。"""
    return _call(
        "RouteTPASS", city=city, route_name=route_name, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 17. get_bus_operator ----------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_operator(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車營運業者資料。"""
    return _call(
        "Operator", city=city, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 18. get_bus_news --------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_news(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車最新消息。"""
    return _call(
        "News", city=city, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 19. get_bus_alert -------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_alert(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車營運通阻資訊。"""
    return _call(
        "Alert", city=city, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 20. get_bus_first_last_trip ---------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_first_last_trip(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車首末班車資訊。"""
    return _call(
        "FirstLastTripInfo", city=city, route_name=route_name, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 21. get_bus_data_version ------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_data_version(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車資料版本資訊。可用於判斷資料是否已更新。"""
    return _call(
        "DataVersion", city=city, service=service,
        top=top, skip=skip, select=select, filter_expr=filter_expr, orderby=orderby,
    )


# ---- 22. get_bus_s2s_travel_time ---------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_s2s_travel_time(
    route_id: str = Field(description="路線ID（RouteID，必填）"),
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車站間旅行時間。需指定RouteID。"""
    if city:
        path = f"/v2/Bus/S2STravelTime/City/{city}/{route_id}"
    else:
        path = f"/v2/Bus/S2STravelTime/InterCity/{route_id}"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 23. get_bus_vehicle -----------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_vehicle(
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查全部車輛"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車車輛資料。不填city則查詢全部車輛。"""
    path = f"/v2/Bus/Vehicle/City/{city}" if city else "/v2/Bus/Vehicle"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ===========================================================================
# v3 DRTS 需求反應式運輸 (tools 24-38)
# ===========================================================================

_DRTS = "/v3/Bus/DRTS"


def _drts_call(resource: str, city: str, route_name: str | None = None,
               service: str = "basic", top=None, skip=None,
               select=None, filter_expr=None, orderby=None) -> dict:
    """DRTS helper — always City-scoped, optional RouteName."""
    path = f"{_DRTS}/{resource}/City/{city}"
    if route_name:
        path = f"{path}/{route_name}"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 24. get_drts_route ------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_route(
    city: str = Field(description="縣市代碼 (e.g. Taipei)"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS需求反應式運輸路線資料。"""
    return _drts_call("Route", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 25. get_drts_stop -------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_stop(
    city: str = Field(description="縣市代碼"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS站牌資料。"""
    return _drts_call("Stop", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 26. get_drts_station ----------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_station(
    city: str = Field(description="縣市代碼"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS站位資料。"""
    return _drts_call("Station", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 27. get_drts_stop_of_route ----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_stop_of_route(
    city: str = Field(description="縣市代碼"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS路線站序資料。"""
    return _drts_call("StopOfRoute", city, route_name=route_name, service=service,
                      top=top, skip=skip, select=select,
                      filter_expr=filter_expr, orderby=orderby)


# ---- 28. get_drts_schedule ---------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_schedule(
    city: str = Field(description="縣市代碼"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS班表資料。"""
    return _drts_call("Schedule", city, route_name=route_name, service=service,
                      top=top, skip=skip, select=select,
                      filter_expr=filter_expr, orderby=orderby)


# ---- 29. get_drts_shape ------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_shape(
    city: str = Field(description="縣市代碼"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS路線線型資料。"""
    return _drts_call("Shape", city, route_name=route_name, service=service,
                      top=top, skip=skip, select=select,
                      filter_expr=filter_expr, orderby=orderby)


# ---- 30. get_drts_realtime_by_frequency --------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_realtime_by_frequency(
    city: str = Field(description="縣市代碼"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS動態定時資料。"""
    return _drts_call("RealTimeByFrequency", city, route_name=route_name,
                      service=service, top=top, skip=skip, select=select,
                      filter_expr=filter_expr, orderby=orderby)


# ---- 31. get_drts_realtime_near_stop -----------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_realtime_near_stop(
    city: str = Field(description="縣市代碼"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS動態定點資料。"""
    return _drts_call("RealTimeNearStop", city, route_name=route_name,
                      service=service, top=top, skip=skip, select=select,
                      filter_expr=filter_expr, orderby=orderby)


# ---- 32. get_drts_estimated_time ---------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_estimated_time(
    city: str = Field(description="縣市代碼"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS預估到站時間。"""
    return _drts_call("EstimatedTimeOfArrival", city, route_name=route_name,
                      service=service, top=top, skip=skip, select=select,
                      filter_expr=filter_expr, orderby=orderby)


# ---- 33. get_drts_fare -------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_fare(
    city: str = Field(description="縣市代碼"),
    route_name: Optional[str] = Field(default=None, description="路線名稱篩選"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS票價資料。"""
    return _drts_call("RouteFare", city, route_name=route_name, service=service,
                      top=top, skip=skip, select=select,
                      filter_expr=filter_expr, orderby=orderby)


# ---- 34. get_drts_booking_rule -----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_booking_rule(
    city: str = Field(description="縣市代碼"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS預約條件與規則。"""
    return _drts_call("BookingRule", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 35. get_drts_alert ------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_alert(
    city: str = Field(description="縣市代碼"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS營運通阻資訊。"""
    return _drts_call("Alert", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 36. get_drts_operator ---------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_operator(
    city: str = Field(description="縣市代碼"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS營運業者資料。"""
    return _drts_call("Operator", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 37. get_drts_vehicle ----------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_vehicle(
    city: str = Field(description="縣市代碼"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS車輛資料。"""
    return _drts_call("Vehicle", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 38. get_drts_s2s_travel_time --------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_drts_s2s_travel_time(
    city: str = Field(description="縣市代碼"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得DRTS站間旅行時間資料。"""
    return _drts_call("S2STravelTime", city, service=service, top=top, skip=skip,
                      select=select, filter_expr=filter_expr, orderby=orderby)


# ===========================================================================
# v3 Shuttle Hospital 醫院接駁車 (tools 39-44)
# ===========================================================================

_SHUTTLE = "/v3/Bus/Shuttle/Hospital"


# ---- 39. get_shuttle_authority -----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_shuttle_authority(
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得醫院接駁車業管機關資料。"""
    return api_get(f"{_SHUTTLE}/Authority", service=service,
                   top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 40. get_shuttle_operator ------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_shuttle_operator(
    authority_code: str = Field(description="業管機關代碼 (AuthorityCode)"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得醫院接駁車營運業者資料。需指定業管機關代碼。"""
    return api_get(f"{_SHUTTLE}/Operator/Authority/{authority_code}",
                   service=service, top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 41. get_shuttle_route ---------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_shuttle_route(
    authority_code: str = Field(description="業管機關代碼 (AuthorityCode)"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得醫院接駁車路線資料。需指定業管機關代碼。"""
    return api_get(f"{_SHUTTLE}/Route/Authority/{authority_code}",
                   service=service, top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 42. get_shuttle_stop ----------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_shuttle_stop(
    authority_code: str = Field(description="業管機關代碼 (AuthorityCode)"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得醫院接駁車站牌資料。需指定業管機關代碼。"""
    return api_get(f"{_SHUTTLE}/Stop/Authority/{authority_code}",
                   service=service, top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 43. get_shuttle_stop_of_route -------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_shuttle_stop_of_route(
    authority_code: str = Field(description="業管機關代碼 (AuthorityCode)"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得醫院接駁車路線站序資料。需指定業管機關代碼。"""
    return api_get(f"{_SHUTTLE}/StopOfRoute/Authority/{authority_code}",
                   service=service, top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 44. get_shuttle_schedule ------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_shuttle_schedule(
    authority_code: str = Field(description="業管機關代碼 (AuthorityCode)"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得醫院接駁車班表資料。需指定業管機關代碼。"""
    return api_get(f"{_SHUTTLE}/Schedule/Authority/{authority_code}",
                   service=service, top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ===========================================================================
# v3 CityBus extras (tools 45-49)
# ===========================================================================

# ---- 45. get_bus_sub_route ---------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_sub_route(
    city: str = Field(description="縣市代碼（必填）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車附屬路線資料（v3）。"""
    return api_get(f"/v3/Bus/SubRoute/City/{city}", service=service,
                   top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 46. get_bus_depot -------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_depot(
    city: str = Field(description="縣市代碼（必填）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車場站/車庫資料（v3）。"""
    return api_get(f"/v3/Bus/Depot/City/{city}", service=service,
                   top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 47. get_bus_vehicle_depot -----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_vehicle_depot(
    city: str = Field(description="縣市代碼（必填）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車車輛車庫對應資料（v3）。"""
    return api_get(f"/v3/Bus/VehicleDepot/City/{city}", service=service,
                   top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 48. get_bus_vehicle_route -----------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_vehicle_route(
    city: str = Field(description="縣市代碼（必填）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車車輛路線對應資料（v3）。"""
    return api_get(f"/v3/Bus/VehicleRoute/City/{city}", service=service,
                   top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ---- 49. get_bus_network -----------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_network(
    city: str = Field(description="縣市代碼（必填）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """取得公車路網資料（v3）。"""
    return api_get(f"/v3/Bus/Network/City/{city}", service=service,
                   top=top, skip=skip, select=select,
                   filter_expr=filter_expr, orderby=orderby)


# ===========================================================================
# Advanced — v2 進階服務 (tools 50-53)
# ===========================================================================

_ADV_RESOURCES_OPERATOR = (
    "Route", "Stop", "Station", "StopOfRoute", "Schedule", "Shape",
    "RealTimeByFrequency", "RealTimeNearStop", "RouteFare",
)

_ADV_RESOURCES_STATION = (
    "Route", "Stop", "StopOfRoute", "Schedule", "Shape",
    "RealTimeByFrequency", "RealTimeNearStop", "EstimatedTimeOfArrival",
)

_ADV_RESOURCES_NEARBY = (
    "Stop", "Station", "RealTimeByFrequency",
)


# ---- 50. get_bus_by_operator -------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_by_operator(
    resource: str = Field(description="查詢資源類型: Route/Stop/Station/StopOfRoute/Schedule/Shape/RealTimeByFrequency/RealTimeNearStop/RouteFare"),
    operator_no: str = Field(description="營運業者編號（必填）"),
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查全部（不分city/intercity）"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="advanced", description="服務層級 (advanced)"),
) -> dict:
    """依營運業者編號查詢公車資料（進階服務）。不填city查全部業者資料。"""
    if resource not in _ADV_RESOURCES_OPERATOR:
        return {"error": f"不支援的資源類型: {resource}。支援: {', '.join(_ADV_RESOURCES_OPERATOR)}", "code": 400}
    if city:
        path = f"/v2/Bus/{resource}/City/{city}/OperatorNo/{operator_no}"
    else:
        path = f"/v2/Bus/{resource}/OperatorNo/{operator_no}"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 51. get_bus_by_station --------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_by_station(
    resource: str = Field(description="查詢資源類型: Route/Stop/StopOfRoute/Schedule/Shape/RealTimeByFrequency/RealTimeNearStop/EstimatedTimeOfArrival"),
    station_id: str = Field(description="站位ID（必填）"),
    city: Optional[str] = Field(default=None, description="縣市代碼。不填則查公路客運 InterCity"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="advanced", description="服務層級 (advanced)"),
) -> dict:
    """依站位ID查詢公車資料（進階服務）。查詢經過指定站位的路線/班表等。"""
    if resource not in _ADV_RESOURCES_STATION:
        return {"error": f"不支援的資源類型: {resource}。支援: {', '.join(_ADV_RESOURCES_STATION)}", "code": 400}
    if city:
        path = f"/v2/Bus/{resource}/City/{city}/PassThrough/Station/{station_id}"
    else:
        path = f"/v2/Bus/{resource}/InterCity/PassThrough/Station/{station_id}"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 52. get_bus_nearby ------------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_nearby(
    resource: str = Field(description="查詢資源類型: Route/Stop/Station/RealTimeByFrequency/RealTimeNearStop/EstimatedTimeOfArrival"),
    lat: float = Field(description="緯度 (e.g. 25.0330)"),
    lon: float = Field(description="經度 (e.g. 121.5654)"),
    distance_m: int = Field(default=500, description="搜尋半徑（公尺），預設500"),
    city: Optional[str] = Field(default=None, description="縣市代碼 (e.g. Taipei)。市區公車必填"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="basic", description="服務層級"),
) -> dict:
    """查詢附近公車資料。依經緯度搜尋指定半徑內的資料。市區公車需填 city。"""
    if resource not in _ADV_RESOURCES_NEARBY:
        return {"error": f"不支援的資源類型: {resource}。支援: {', '.join(_ADV_RESOURCES_NEARBY)}", "code": 400}
    if city:
        path = f"/v2/Bus/{resource}/City/{city}"
    else:
        path = f"/v2/Bus/{resource}/InterCity"
    params = {"$spatialFilter": f"nearby({lat},{lon},{distance_m})"}
    return api_get(path, service=service, params=params, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)


# ---- 53. get_bus_change_log --------------------------------------------

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def get_bus_change_log(
    city: str = Field(description="縣市代碼（必填）"),
    start_date: str = Field(description="起始日期 (yyyy-MM-dd)"),
    end_date: str = Field(description="結束日期 (yyyy-MM-dd)"),
    change_type: str = Field(default="Route", description="異動類型: Route 或 Stop"),
    record_id: Optional[str] = Field(default=None, description="RouteID 或 StopID。不填則查全部"),
    top: Optional[int] = Field(default=None, description="限制回傳筆數"),
    skip: Optional[int] = Field(default=None, description="跳過前N筆"),
    select: Optional[str] = Field(default=None, description="挑選欄位，逗號分隔"),
    filter_expr: Optional[str] = Field(default=None, description="OData $filter"),
    orderby: Optional[str] = Field(default=None, description="OData $orderby"),
    service: str = Field(default="advanced", description="服務層級 (advanced)"),
) -> dict:
    """查詢公車異動檔（進階服務）。可查路線或站牌在指定日期區間的異動紀錄。"""
    if change_type not in ("Route", "Stop"):
        return {"error": "change_type 須為 Route 或 Stop", "code": 400}
    path = f"/v2/Change/Bus/{change_type}/ChangeLog/{start_date}/to/{end_date}/City/{city}"
    if record_id:
        path = f"{path}/{record_id}"
    return api_get(path, service=service, top=top, skip=skip,
                   select=select, filter_expr=filter_expr, orderby=orderby)
