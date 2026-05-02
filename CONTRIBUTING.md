# Contributing to mcp-tdx-bus

## Development Setup

```bash
pip install -e .
cp .env.example .env
# Fill in TDX_CLIENT_ID and TDX_CLIENT_SECRET
```

## Adding a New Tool

1. Check `_spec/tool-manifest.json` for the tool definition
2. Implement the `@mcp.tool()` function in the appropriate `tools/*_tools.py` module
3. Use `api_get(path, service, ...)` from `tools/base_tool.py`
4. Uncomment the corresponding `import` in `mcp_server.py`
5. Run tests: `python3 tests/test_all_tools.py && python3 _tests/test_tools_mock.py`

## Code Style

- Python 3.10+, type hints encouraged
- Tool names: `get_{resource}` in snake_case
- One tool per API endpoint (or consolidated group)
- All secrets via environment variables

## Testing

- **Mock tests** (`_tests/`): No API key needed, test logic with mocked HTTP
- **Registration tests** (`tests/`): Verify tools load correctly
- **E2E tests**: Require real `TDX_CLIENT_ID` + `TDX_CLIENT_SECRET`
