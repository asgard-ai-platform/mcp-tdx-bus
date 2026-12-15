# mcp-tdx-bus

[![PyPI version](https://img.shields.io/pypi/v/mcp-tdx-bus)](https://pypi.org/project/mcp-tdx-bus/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-tdx-bus)](https://pypi.org/project/mcp-tdx-bus/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub release](https://img.shields.io/github/v/release/asgard-ai-platform/mcp-tdx-bus)](https://github.com/asgard-ai-platform/mcp-tdx-bus/releases)
[![Publish to PyPI](https://github.com/asgard-ai-platform/mcp-tdx-bus/actions/workflows/publish.yml/badge.svg)](https://github.com/asgard-ai-platform/mcp-tdx-bus/actions/workflows/publish.yml)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)

[TDX 運輸資料流通服務平臺](https://tdx.transportdata.tw/) MCP Server — **公車與客運**。

公車與公路客運資料工具 — 路線、站位、即時到站、班表、業者、需求反應式運輸 (DRTS)、醫院接駁。涵蓋全台市區公車與公路客運共 53 個工具。

[English](README.md)

[Asgard AI Platform](https://github.com/asgard-ai-platform) 開源生態系的一部分。

## 使用情境

- **查公車** — `Find bus arrivals near me`
- **規劃路線** — `Plan bus route from A to B`
- **查業者電話** — `Look up bus operator contact info`

## 快速開始

### 安裝

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-tdx-bus.git
```

或 clone 後在本機安裝：

```bash
git clone https://github.com/asgard-ai-platform/mcp-tdx-bus.git
cd mcp-tdx-bus
uv venv && source .venv/bin/activate
uv pip install -e .
```

### 設定

1. 至 [TDX 註冊頁](https://tdx.transportdata.tw/register) 註冊會員
2. 進入「會員中心 → API 金鑰」取得 `Client ID` / `Client Secret`
3. 設定環境變數：

```bash
cp .env.example .env
# Edit .env:
# TDX_CLIENT_ID=your_client_id
# TDX_CLIENT_SECRET=your_client_secret
```

### 啟動

```bash
python mcp_server.py
```

### 搭配 Claude Code 使用

安裝後，以入口指令 `mcp-tdx-bus` 註冊 server：

```bash
claude mcp add --transport stdio tdx-bus -e TDX_CLIENT_ID=your_client_id -e TDX_CLIENT_SECRET=your_client_secret -- mcp-tdx-bus
```

### 搭配 Claude Desktop 使用

加入 `claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "tdx-bus": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/asgard-ai-platform/mcp-tdx-bus.git", "mcp-tdx-bus"],
      "env": {
        "TDX_CLIENT_ID": "your_client_id",
        "TDX_CLIENT_SECRET": "your_client_secret"
      }
    }
  }
}
```

## 工具（53）

本 server 提供 **53 個工具**，涵蓋 公車與客運 範疇。

啟動 server 後可透過 MCP 的 `tools/list` 方法列舉，或參考 [`mcp_server.py`](mcp_server.py) 中匯入的模組。

### Bus (53)

| 工具 | 說明 |
|------|-------------|
| `get_bus_route` | 取得公車路線資料。市區公車填city，公路客運不填city。支援按路線名/業者/站位/附近篩選。 |
| `get_bus_stop` | 取得公車站牌資料。 |
| `get_bus_station` | 取得公車站位資料。 |
| `get_bus_station_group` | 取得公車組站位資料。將鄰近站牌歸為同一組站位。 |
| `get_bus_stop_of_route` | 取得公車路線站序資料。含每條路線的站牌順序。 |
| `get_bus_display_stop_of_route` | 取得公車顯示用路線站序資料。適合前端顯示用途。 |
| `get_bus_schedule` | 取得公車班表資料。含發車時刻與班次頻率。 |
| `get_bus_daily_timetable` | 取得公車每日時刻表。 |
| `get_bus_daily_stop_timetable` | 取得公車每日站別時刻表。僅市區公車（無公路客運端點）。 |
| `get_bus_realtime_by_frequency` | 取得公車動態定時資料(A1)。含公車目前位置與速度。 |
| `get_bus_realtime_near_stop` | 取得公車動態定點資料(A2)。含公車到離站狀態。 |
| `get_bus_estimated_time` | 取得公車預估到站時間(ETA)。 |
| `get_bus_shape` | 取得公車路線線型(GeoJSON)。 |
| `get_bus_route_fare` | 取得公車票價資料。 |
| `get_bus_route_network` | 取得公車路線網路拓樸資料。僅市區公車。 |
| `get_bus_route_tpass` | 取得公車TPASS通勤月票適用路線資料。 |
| `get_bus_operator` | 取得公車營運業者資料。 |
| `get_bus_news` | 取得公車最新消息。 |
| `get_bus_alert` | 取得公車營運通阻資訊。 |
| `get_bus_first_last_trip` | 取得公車首末班車資訊。 |
| `get_bus_data_version` | 取得公車資料版本資訊。可用於判斷資料是否已更新。 |
| `get_bus_s2s_travel_time` | 取得公車站間旅行時間。需指定RouteID。 |
| `get_bus_vehicle` | 取得公車車輛資料。不填city則查詢全部車輛。 |
| `get_drts_route` | 取得DRTS需求反應式運輸路線資料。 |
| `get_drts_stop` | 取得DRTS站牌資料。 |
| `get_drts_station` | 取得DRTS站位資料。 |
| `get_drts_stop_of_route` | 取得DRTS路線站序資料。 |
| `get_drts_schedule` | 取得DRTS班表資料。 |
| `get_drts_shape` | 取得DRTS路線線型資料。 |
| `get_drts_realtime_by_frequency` | 取得DRTS動態定時資料。 |
| `get_drts_realtime_near_stop` | 取得DRTS動態定點資料。 |
| `get_drts_estimated_time` | 取得DRTS預估到站時間。 |
| `get_drts_fare` | 取得DRTS票價資料。 |
| `get_drts_booking_rule` | 取得DRTS預約條件與規則。 |
| `get_drts_alert` | 取得DRTS營運通阻資訊。 |
| `get_drts_operator` | 取得DRTS營運業者資料。 |
| `get_drts_vehicle` | 取得DRTS車輛資料。 |
| `get_drts_s2s_travel_time` | 取得DRTS站間旅行時間資料。 |
| `get_shuttle_authority` | 取得醫院接駁車業管機關資料。 |
| `get_shuttle_operator` | 取得醫院接駁車營運業者資料。需指定業管機關代碼。 |
| `get_shuttle_route` | 取得醫院接駁車路線資料。需指定業管機關代碼。 |
| `get_shuttle_stop` | 取得醫院接駁車站牌資料。需指定業管機關代碼。 |
| `get_shuttle_stop_of_route` | 取得醫院接駁車路線站序資料。需指定業管機關代碼。 |
| `get_shuttle_schedule` | 取得醫院接駁車班表資料。需指定業管機關代碼。 |
| `get_bus_sub_route` | 取得公車附屬路線資料（v3）。 |
| `get_bus_depot` | 取得公車場站/車庫資料（v3）。 |
| `get_bus_vehicle_depot` | 取得公車車輛車庫對應資料（v3）。 |
| `get_bus_vehicle_route` | 取得公車車輛路線對應資料（v3）。 |
| `get_bus_network` | 取得公車路網資料（v3）。 |
| `get_bus_by_operator` | 依營運業者編號查詢公車資料（進階服務）。不填city查全部業者資料。 |
| `get_bus_by_station` | 依站位ID查詢公車資料（進階服務）。查詢經過指定站位的路線/班表等。 |
| `get_bus_nearby` | 查詢附近公車資料。依經緯度搜尋指定半徑內的資料。市區公車需填 city。 |
| `get_bus_change_log` | 查詢公車異動檔（進階服務）。可查路線或站牌在指定日期區間的異動紀錄。 |

## 測試

```bash
# E2E 煙霧測試（需真實 TDX 憑證）
TDX_CLIENT_ID=xxx TDX_CLIENT_SECRET=yyy python tests/test_all_tools.py
```

## 授權

MIT — 詳見 [LICENSE](LICENSE)

## 相關套件

本 server 是一系列以情境為導向的 TDX MCP 之一：

- [mcp-tdx-bus](https://github.com/asgard-ai-platform/mcp-tdx-bus) — 公車與客運
- [mcp-tdx-rail](https://github.com/asgard-ai-platform/mcp-tdx-rail) — 軌道運輸
- [mcp-tdx-tourism](https://github.com/asgard-ai-platform/mcp-tdx-tourism) — 觀光
- [mcp-tdx-traffic](https://github.com/asgard-ai-platform/mcp-tdx-traffic) — 路況與路網
- [mcp-tdx-mobility](https://github.com/asgard-ai-platform/mcp-tdx-mobility) — 停車/單車/充電
- [mcp-tdx-airport](https://github.com/asgard-ai-platform/mcp-tdx-airport) — 航空航運
- [mcp-tdx-meta](https://github.com/asgard-ai-platform/mcp-tdx-meta) — 綜合服務（GIS/MaaS/Geocoding 等）
