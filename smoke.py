"""End-to-end stdio test. Use --live with powered glasses nearby."""

import json
import subprocess
import sys

requests = [
    (
        "initialize",
        {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "smoke", "version": "1"},
        },
    ),
    ("notifications/initialized", {}),
    ("tools/list", {}),
]
denied = [
    "invalid",
    "approve",
    "revoke",
    "camera.capture",
    "publish",
    "sdk",
    "install",
    "update",
]
actions = denied + ["registry", "permissions", "workflow"]
if "--live" in sys.argv:
    actions += ["devices", "mentra", "status", "loop", "profile", "workflow"]
requests.extend(
    ("tools/call", {"name": "bloodlink", "arguments": {"action": a}}) for a in actions
)
lines = []
for i, (method, params) in enumerate(requests):
    msg = {"jsonrpc": "2.0", "method": method, "params": params}
    if i != 1:
        msg["id"] = i
    lines.append(json.dumps(msg))
p = subprocess.run(
    ["./bloodlink-mcp"],
    input="\n".join(lines) + "\n",
    text=True,
    capture_output=True,
    timeout=300,
    check=True,
)
results = {m["id"]: m for m in map(json.loads, p.stdout.splitlines())}
assert results[2]["result"]["tools"][0]["name"] == "bloodlink"
for i, action in enumerate(actions, 3):
    response = results[i]
    if action in denied:
        assert "error" in response or response["result"]["isError"]
        continue
    result = response["result"]
    text = result["content"][0]["text"]
    assert not result.get("isError"), text
    data = json.loads(text)
    if action == "registry":
        assert any(x["id"] == "mentra-live" and x["origin"] == "builtin" for x in data)
    elif action == "permissions":
        assert "active" in data
    elif action == "devices":
        assert data["mentra_ble"]
    elif action == "profile":
        assert data["services"] and data["capabilities"]
    elif action == "workflow":
        assert data["next"]["stage"]
    elif action == "loop":
        assert data["passed"] and len(data["workflow"]["verified"]) == 2
        print(
            "Live reads",
            data["results"],
            "next",
            data["workflow"]["next"].get("capability"),
        )
    else:
        assert data["transport"] == "BLE"
    print(action, "OK")
print("MCP smoke passed")
