#!/usr/bin/env python3
"""Search open EU & UK IT tenders and triage the top result with the TenderDispatch MCP server.

Standard library only (Python 3.8+). No account or API key needed.
Usage: python3 examples/python_example.py
"""
import json
import sys
import urllib.request

ENDPOINT = "https://tenderdispatch.com/mcp"

# Edit this profile to describe your company.
PROFILE = {
    "capabilities": ["web development", "drupal", "accessibility"],
    "countries": ["FR", "BE"],
    "size": "small",
}


def rpc(method, params=None, req_id=1):
    payload = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        payload["params"] = params
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "tenderdispatch-mcp-example/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8")
    msg = json.loads(body)
    if "error" in msg:
        raise RuntimeError(f"{method} failed: {msg['error']}")
    return msg["result"]


def call_tool(name, arguments, req_id):
    result = rpc("tools/call", {"name": name, "arguments": arguments}, req_id)
    if result.get("isError"):
        raise RuntimeError(f"{name} returned an error: {result['content'][0]['text']}")
    return result


def main():
    search = call_tool(
        "search_tenders",
        {"country": "FR,BE", "closing_within_days": 45, "min_days_left": 7, "limit": 5},
        req_id=1,
    )
    print(search["content"][0]["text"])

    tenders = search.get("structuredContent", {}).get("tenders", [])
    if not tenders:
        print("No matching open tenders right now.")
        return 0

    top = tenders[0]
    print(f"\n== Triage for {top['id']} ==\n")
    triage = call_tool("triage_tender", {"id": top["id"], "profile": PROFILE}, req_id=2)
    print(triage["content"][0]["text"])
    call = triage.get("structuredContent", {}).get("call")
    print(f"\nStructured call: {call}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
