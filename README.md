# BloodLink

**Give a coding agent a way to learn a device and share what it learns.**

BloodLink is a local hardware runtime written in Blood. An agent can discover devices, inspect an approved target, check the adapter catalog and help develop a missing capability. A reviewed adapter gives the CLI and MCP clients the same operation without recompiling the runtime.

[![Checks](https://github.com/mrdulasolutions/bloodlink/actions/workflows/checks.yml/badge.svg)](https://github.com/mrdulasolutions/bloodlink/actions/workflows/checks.yml)
[Quickstart](#quickstart) · [Connect an agent](#connect-an-agent) · [SDK](https://github.com/mrdulasolutions/bloodlink-sdk) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry) · [Architecture](docs/architecture.md) · [Changelog](CHANGELOG.md)

**0.4 preview · Linux x86-64** · The compiler, a device account and physical hardware are all optional for the packaged demo.

## Try the idea

A sensor sends temperature as a count of tenths of a degree. The adapter defines the conversion once. Any connected client can call it by name.

```console
$ ./bloodlink verify demo-sensor temperature.read 235 23.5
```

| Target | Capability | Raw input | Returned value | Evidence |
|---|---|---:|---:|---|
| demo-sensor | temperature.read | 235 | 23.5 | Fixture passed |

This example runs locally against synthetic input. Try changing the expected value to `24` to see a failed check. For live devices, the runtime distinguishes hardware replies from offline examples.

## Quickstart

On Linux x86-64 with glibc and `libsystemd.so.0`, download the Linux archive from [GitHub Releases](https://github.com/mrdulasolutions/bloodlink/releases) or the latest successful [Checks run](https://github.com/mrdulasolutions/bloodlink/actions/workflows/checks.yml). Keep the archive beside its SHA256SUMS file.

```sh
sha256sum -c SHA256SUMS
mkdir bloodlink-run
tar -xzf bloodlink-linux-x86_64.tar.gz -C bloodlink-run
cd bloodlink-run
./bloodlink demo
./bloodlink registry
```

Or build from source with [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26), Clang 16+, Git and the systemd development library (`libsystemd-dev` on Ubuntu). The initial build fetches locked Blood packages.

```sh
git clone https://github.com/mrdulasolutions/bloodlink.git
cd bloodlink
blood check
blood test
blood build --opt 1 -o bloodlink
blood run tests/acceptance.blood
./bloodlink demo
```

Run from the checkout or extracted directory. The binary uses the adjacent catalog and examples. A private `.local/` workspace holds grants, observations, installed definitions and adapter drafts.

## Build a new adapter in one checkout

The following is the same path covered by [CI](tests/acceptance.blood). Pick an unused ID when repeating the exercise.

```sh
./bloodlink sdk scaffold field-probe
./bloodlink sdk test field-probe
./bloodlink install .local/sdk/field-probe/manifest.json
./bloodlink capabilities field-probe
./bloodlink invoke field-probe temperature.read 235
./bloodlink loop field-probe temperature.read 235 23.5
```

The scaffold contains two actions and three input/output fixtures. The loop returns an observation and the next task. Change the draft before installation to experiment with a different conversion. Installed IDs are immutable within a workspace.

A second example uses a different contract.

```sh
./bloodlink install examples/labels/manifest.json
./bloodlink invoke shelf-label label.format 02
```

The result is `Shelf 02`. Both adapters were added after compilation.

## Connect an agent

Launch `./bloodlink mcp` from the directory containing the catalog. Configure the working directory in your client if it starts elsewhere. The [project configuration](.mcp.json) assumes the project root.

```json
{
  "mcpServers": {
    "bloodlink": { "command": "/absolute/path/to/bloodlink", "args": ["mcp"], "cwd": "/absolute/path/to" }
  }
}
```

The server exposes one tool named `bloodlink`. After the field-probe exercise, call it with

```json
{"action":"verify","target":"field-probe","capability":"temperature.read","input":"235","expected":"23.5"}
```

A useful first prompt for an agent with local tools is

> Discover my devices and compare their public model IDs with available adapters. Show me what can be read now and what needs research. For an approved target, run the loop, follow the development skill and report evidence for each capability. Keep private identifiers out of searches.

The [agent skill](skills/bloodlink-adapter/SKILL.md) describes the research and test cycle. BloodLink supplies the observations, workspace, operation evaluator and next task. The agent supplies web research, engineering judgment and file edits. An MCP-only client cannot install adapters, grant access or submit pull requests.

## Connect hardware

Run `./bloodlink devices`. Inspect the returned USB selectors, supported Bluetooth peripherals and installed adapters. Copy a selector for a device you own.

```sh
target='usb:1234:abcd:1-2'  # replace with your selector
./bloodlink capabilities "$target"
./bloodlink approve "$target"
./bloodlink loop "$target"
./bloodlink profile "$target"
./bloodlink revoke
```

A grant covers one selector in this workspace for one hour. The Bluetooth path needs Linux BlueZ and the system D-Bus. The USB path reads kernel descriptors without opening raw endpoints.

| Path | Available now | Evidence and limits |
|---|---|---|
| [Virtual operations](examples/temperature) | Decimal scaling, text prefixes and constants | Offline fixtures and CLI/MCP tests |
| [Linux USB](docs/usb.md) | Enumerate descriptors, generate a model draft, expose selected fields | Host inventory and synthetic permission tests. No raw commands |
| [Bluetooth LE reference driver](docs/mentra.md) | Mentra Live service discovery, battery, voltage, readiness and charging | Linux BlueZ via sd-bus. No camera, audio or settings operations |
| Serial and network | SDK transport labels | No live transport implementations yet |

The goal is to make new hardware reusable across agents. Today, new actions can use the [reviewed operations](REGISTRY.md#operation-bindings). A proprietary protocol outside that set still requires a transport implementation and review.

## From one device to the next

```mermaid
flowchart LR
    A[Discover] --> B[Inspect approved device]
    B --> C{Adapter available?}
    C -->|Yes| D[Invoke and verify]
    C -->|No| E[Research public protocol]
    E --> F[Draft and test]
    F --> G[Review and install]
    G --> D
    G --> H[Optional registry PR]
    H --> I[Other agents]
```

| Repository | Responsibility |
|---|---|
| [BloodLink](https://github.com/mrdulasolutions/bloodlink) | Hardware access, capability routing, evidence, permissions, CLI and MCP |
| [BloodLink SDK](https://github.com/mrdulasolutions/bloodlink-sdk) | Drafts, fixture tests, research notes, agent skill and schemas |
| [BloodLink Registry](https://github.com/mrdulasolutions/bloodlink-registry) | Reviewable definitions, validation, catalog indexing and distribution |

Use `./bloodlink search` offline. Run `./bloodlink update` to refresh the [pinned catalog](https://github.com/mrdulasolutions/bloodlink-registry/tree/59d51635439026e406001a4731ef0e8bca894c19/catalog). Local drafts stay private. `./bloodlink publish FILE` previews the public manifest. Only `--submit` starts the GitHub contribution process. Review the [preview security guidance](SECURITY.md#network-access-in-the-preview) before supplying a token.

[Command reference](docs/commands.md) · [Agent workflow](WORKFLOW.md) · [Contribution guide](CONTRIBUTING.md) · [Security](SECURITY.md)
