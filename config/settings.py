"""
TDX (運輸資料流通服務平臺) API 設定

認證方式：OAuth2 Client Credentials → Bearer Token
Token 端點：POST https://tdx.transportdata.tw/auth/realms/TDXConnect/protocol/openid-connect/token
API 呼叫：GET with Authorization: Bearer {access_token}

服務層級：basic / advanced / premium / historical / tourism / cwa / maas
"""
import os
import time
import threading

# --- 環境變數 ---
TDX_CLIENT_ID = os.environ.get("TDX_CLIENT_ID", "")
TDX_CLIENT_SECRET = os.environ.get("TDX_CLIENT_SECRET", "")

# --- Token 端點 ---
TOKEN_URL = "https://tdx.transportdata.tw/auth/realms/TDXConnect/protocol/openid-connect/token"

# --- API Base URLs（依服務層級） ---
BASE_URLS = {
    "basic": "https://tdx.transportdata.tw/api/basic",
    "advanced": "https://tdx.transportdata.tw/api/advanced",
    "premium": "https://tdx.transportdata.tw/api/premium",
    "historical": "https://tdx.transportdata.tw/api/historical",
    "tourism": "https://tdx.transportdata.tw/api/tourism",
    "cwa": "https://tdx.transportdata.tw/api/cwa",
    "maas": "https://tdx.transportdata.tw/api/maas",
}

# --- Token 快取 ---
_token_lock = threading.Lock()
_cached_token = None
_token_expiry = 0


def _fetch_token():
    """從 TDX Token 端點取得新 access_token。"""
    import requests

    if not TDX_CLIENT_ID or not TDX_CLIENT_SECRET:
        raise RuntimeError(
            "TDX_CLIENT_ID and TDX_CLIENT_SECRET must be set. "
            "Register at https://tdx.transportdata.tw/register"
        )

    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": TDX_CLIENT_ID,
            "client_secret": TDX_CLIENT_SECRET,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data["access_token"], data.get("expires_in", 86400)


def get_access_token():
    """取得有效的 access_token（帶快取，thread-safe）。

    Token 在過期前 5 分鐘自動更新。
    """
    global _cached_token, _token_expiry

    with _token_lock:
        now = time.time()
        if _cached_token and now < _token_expiry - 300:
            return _cached_token

        token, expires_in = _fetch_token()
        _cached_token = token
        _token_expiry = now + expires_in
        return _cached_token


def get_headers():
    """取得帶 Bearer Token 的 HTTP headers。"""
    token = get_access_token()
    return {
        "Authorization": f"Bearer {token}",
        "Accept-Encoding": "gzip, deflate",
    }


def get_url(path, service="basic"):
    """組合完整 API URL。

    Args:
        path: API 路徑（e.g. "/v2/Bus/Route/City/Taipei"）
        service: 服務層級（basic / advanced / premium / historical / tourism / cwa / maas）

    Returns:
        完整 URL
    """
    base = BASE_URLS.get(service)
    if not base:
        raise ValueError(f"Unknown service tier: {service}. Valid: {list(BASE_URLS.keys())}")
    return f"{base}{path}"


# --- 城市代碼對照表 ---
CITY_CODES = {
    "Taipei": "臺北市",
    "NewTaipei": "新北市",
    "Taoyuan": "桃園市",
    "Taichung": "臺中市",
    "Tainan": "臺南市",
    "Kaohsiung": "高雄市",
    "Keelung": "基隆市",
    "Hsinchu": "新竹市",
    "HsinchuCounty": "新竹縣",
    "MiaoliCounty": "苗栗縣",
    "ChanghuaCounty": "彰化縣",
    "NantouCounty": "南投縣",
    "YunlinCounty": "雲林縣",
    "ChiayiCounty": "嘉義縣",
    "Chiayi": "嘉義市",
    "PingtungCounty": "屏東縣",
    "YilanCounty": "宜蘭縣",
    "TaitungCounty": "臺東縣",
    "HualienCounty": "花蓮縣",
    "PenghuCounty": "澎湖縣",
    "KinmenCounty": "金門縣",
    "LienchiangCounty": "連江縣",
}

# --- 捷運系統代碼 ---
METRO_SYSTEMS = {
    "TRTC": "臺北捷運",
    "KRTC": "高雄捷運",
    "TYMC": "桃園捷運",
    "KLRT": "高雄輕軌",
    "TMRT": "臺中捷運",
}
