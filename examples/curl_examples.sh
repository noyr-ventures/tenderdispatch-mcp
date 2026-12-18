#!/usr/bin/env bash
# Call the TenderDispatch remote MCP server with curl. No account or API key needed.
# Usage: bash examples/curl_examples.sh
set -euo pipefail

ENDPOINT="https://tenderdispatch.com/mcp"
HDR_CT='content-type: application/json'
HDR_ACCEPT='accept: application/json, text/event-stream'

rpc() {
  curl -sS --fail-with-body -X POST "$ENDPOINT" -H "$HDR_CT" -H "$HDR_ACCEPT" -d "$1"
  echo
}

echo "== initialize =="
rpc '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl-example","version":"1.0.0"}}}'

echo "== tools/list =="
rpc '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'

echo "== stats =="
rpc '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"stats","arguments":{}}}'

echo "== search_tenders: IT tenders in France closing within 30 days =="
rpc '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"search_tenders","arguments":{"country":"FR","closing_within_days":30,"limit":3}}}'
