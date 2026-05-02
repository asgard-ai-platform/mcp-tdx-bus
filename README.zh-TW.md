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

### 從 PyPI 安裝

```bash
pip install mcp-tdx-bus
```

### 或 clone 後本地安裝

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
# 編輯 .env：
# TDX_CLIENT_ID=your_client_id
# TDX_CLIENT_SECRET=your_client_secret
```

### 啟動

```bash
python mcp_server.py
```

### Claude Code / Claude Desktop 整合

```json
{
  "mcpServers": {
    "tdx-bus": {
      "command": "python",
      "args": ["mcp_server.py"],
      "cwd": "/path/to/mcp-tdx-bus",
      "env": {
        "TDX_CLIENT_ID": "your_client_id",
        "TDX_CLIENT_SECRET": "your_client_secret"
      }
    }
  }
}
```

## 工具列表

本 server 提供 **53 個工具**，涵蓋 公車與客運 範疇。

啟動 server 後可透過 MCP 的 `tools/list` 方法列舉，或參考 [`mcp_server.py`](mcp_server.py) 中匯入的模組。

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
