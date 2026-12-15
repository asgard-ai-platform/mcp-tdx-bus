# MCP TDX Bus

[![PyPI version](https://img.shields.io/pypi/v/mcp-tdx-bus)](https://pypi.org/project/mcp-tdx-bus/)
[![Python versions](https://img.shields.io/pypi/pyversions/mcp-tdx-bus)](https://pypi.org/project/mcp-tdx-bus/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/asgard-ai-platform/mcp-tdx-bus)](https://github.com/asgard-ai-platform/mcp-tdx-bus/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/asgard-ai-platform/mcp-tdx-bus)](https://github.com/asgard-ai-platform/mcp-tdx-bus/issues)
[![GitHub last commit](https://img.shields.io/github/last-commit/asgard-ai-platform/mcp-tdx-bus)](https://github.com/asgard-ai-platform/mcp-tdx-bus/commits/main)
[![MCP](https://img.shields.io/badge/MCP-compatible-blue)](https://modelcontextprotocol.io/)
[![GitHub release](https://img.shields.io/github/v/release/asgard-ai-platform/mcp-tdx-bus)](https://github.com/asgard-ai-platform/mcp-tdx-bus/releases)
[![Publish to PyPI](https://github.com/asgard-ai-platform/mcp-tdx-bus/actions/workflows/publish.yml/badge.svg)](https://github.com/asgard-ai-platform/mcp-tdx-bus/actions/workflows/publish.yml)

[繁體中文](README.zh-TW.md)

MCP Server for [TDX (Transport Data eXchange, 運輸資料流通服務平臺)](https://tdx.transportdata.tw/) — **Bus & InterCity Coach**.

Bus and intercity coach data tools — routes, stops, real-time arrivals, schedules, operators, DRTS, hospital shuttles. 53 tools covering CityBus and InterCityBus across all Taiwan cities.

Part of the [Asgard AI Platform](https://github.com/asgard-ai-platform) open-source ecosystem.

## What This Does

- **53 tools** exposed over MCP (stdio) that wrap the TDX (Transport Data eXchange) API
- Authenticates to TDX with OAuth2 client credentials (`TDX_CLIENT_ID` / `TDX_CLIENT_SECRET`)

### Use Cases

- **Find bus arrivals near me** — `查公車`
- **Plan bus route from A to B** — `規劃路線`
- **Look up bus operator contact info** — `查業者電話`

## Quick Start

### Install

```bash
pip install git+https://github.com/asgard-ai-platform/mcp-tdx-bus.git
```

Or clone and install locally:

```bash
git clone https://github.com/asgard-ai-platform/mcp-tdx-bus.git
cd mcp-tdx-bus
uv venv && source .venv/bin/activate
uv pip install -e .
```

### Configure

1. Register at [TDX Portal](https://tdx.transportdata.tw/register)
2. Go to **會員中心 → API 金鑰** to obtain your `Client ID` / `Client Secret`
3. Set environment variables:

```bash
cp .env.example .env
# Edit .env:
# TDX_CLIENT_ID=your_client_id
# TDX_CLIENT_SECRET=your_client_secret
```

### Run

```bash
python mcp_server.py
```

### Use with Claude Code

After installing, register the server with the entry point `mcp-tdx-bus`:

```bash
claude mcp add --transport stdio tdx-bus -e TDX_CLIENT_ID=your_client_id -e TDX_CLIENT_SECRET=your_client_secret -- mcp-tdx-bus
```

### Use with Claude Desktop

Add to your `claude_desktop_config.json`:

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

## Tools (53)

This server exposes **53 tools** across the Bus & InterCity Coach domain.

Run the server and use `tools/list` MCP method to enumerate them, or see [`mcp_server.py`](mcp_server.py) for the imported modules.

### Bus (53)

| Tool | Description |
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

## Testing

```bash
# E2E smoke test (requires real TDX credentials)
TDX_CLIENT_ID=xxx TDX_CLIENT_SECRET=yyy python tests/test_all_tools.py
```

## License

MIT — see [LICENSE](LICENSE)

## See Also

This server is one of several [scenario-focused TDX MCPs](https://github.com/asgard-ai-platform):

- [mcp-tdx-bus](https://github.com/asgard-ai-platform/mcp-tdx-bus) — 公車與客運
- [mcp-tdx-rail](https://github.com/asgard-ai-platform/mcp-tdx-rail) — 軌道運輸
- [mcp-tdx-tourism](https://github.com/asgard-ai-platform/mcp-tdx-tourism) — 觀光
- [mcp-tdx-traffic](https://github.com/asgard-ai-platform/mcp-tdx-traffic) — 路況與路網
- [mcp-tdx-mobility](https://github.com/asgard-ai-platform/mcp-tdx-mobility) — 停車/單車/充電
- [mcp-tdx-airport](https://github.com/asgard-ai-platform/mcp-tdx-airport) — 航空航運
- [mcp-tdx-meta](https://github.com/asgard-ai-platform/mcp-tdx-meta) — 綜合服務（GIS/MaaS/Geocoding 等）
