#!/bin/sh
# Exercise the compiled public interfaces in a new, hardware-free workspace.
set -eu
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
cp -R bloodlink bloodlink-mcp catalog examples "$work"
cd "$work"
./bloodlink registry check
./bloodlink demo | jq -e '.observation.evidence=="fixture_passed" and .observation.value=="23.5"' >/dev/null
./bloodlink sdk scaffold field-probe
./bloodlink sdk test field-probe
./bloodlink sdk plan field-probe | jq -e '.stage=="research"' >/dev/null
./bloodlink publish .local/sdk/field-probe/manifest.json | jq -e '.submitted==false' >/dev/null
./bloodlink install .local/sdk/field-probe/manifest.json
./bloodlink capabilities field-probe | jq -e '.actions|length==2' >/dev/null
./bloodlink invoke field-probe temperature.read 235 | jq -e '.value=="23.5"' >/dev/null
./bloodlink verify field-probe temperature.read 235 23.5
if ./bloodlink verify field-probe temperature.read 235 123 2>/dev/null; then exit 1; fi
./bloodlink profile field-probe | jq -e '.value=="23.5"' >/dev/null
./bloodlink install examples/labels/manifest.json
./bloodlink verify shelf-label label.format 02 'Shelf 02'
./bloodlink install examples/usb/manifest.json
if ./bloodlink invoke desk-inventory model.read usb:0000:0000:1-1 2>/dev/null; then exit 1; fi
for name in labels temperature usb; do
    ./bloodlink sdk test-file "examples/$name/manifest.json" "examples/$name/fixtures.json"
done
./bloodlink-mcp > replies.jsonl <<'RPC'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"check","version":"1"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"bloodlink","arguments":{"action":"verify","target":"field-probe","capability":"temperature.read","input":"235","expected":"23.5"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"bloodlink","arguments":{"action":"approve","target":"AA:BB:CC:DD:EE:FF"}}}
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"bloodlink","arguments":{"action":"invoke","target":"shelf-label","capability":"label.format","input":"02"}}}
{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"bloodlink","arguments":{"action":"publish"}}}
RPC
jq -es '
  def reply($id): map(select(.id==$id))[0];
  def denied($id): reply($id) | (.error!=null or .result.isError==true);
  (reply(2).result.tools[0].name=="bloodlink") and
  (reply(3).result.content[0].text|fromjson|.value=="23.5" and .evidence=="fixture_passed") and
  (reply(5).result.content[0].text|fromjson|.value=="Shelf 02") and
  denied(4) and denied(6)' replies.jsonl >/dev/null
printf 'tampered' >> .local/registry/field-probe.json
if ./bloodlink invoke field-probe temperature.read 235 2>/dev/null; then exit 1; fi
echo "CLI, SDK, installed adapters, MCP, permissions and tamper checks passed."
