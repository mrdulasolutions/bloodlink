# Contribute to BloodLink

Choose the [SDK](https://github.com/mrdulasolutions/bloodlink-sdk) for new draft operations or test tooling, the [registry](https://github.com/mrdulasolutions/bloodlink-registry) for public definitions, and this repository for runtime behavior.

## Develop an adapter

1. Follow [the SDK cycle](WORKFLOW.md) using a new ID. Include known-good, boundary and malformed inputs.
2. Check the [manifest contract](REGISTRY.md), test the adapter and verify the exact output through CLI and MCP. Describe physical testing separately.
3. Review all fields with `./bloodlink publish path/to/manifest.json`. The preview stays local.
4. To publish a new ID, run the same command with `--submit`. Set `GH_TOKEN` or `GITHUB_TOKEN` in the submitting process only. Use a short-lived GitHub token with access to create the contribution branch and open a pull request. It can create a fork and public branch, then opens a pull request with the validated manifest and rebuilt index. Add evidence to the PR. A failed PR request may leave a public branch. Existing IDs require a manual version review.

## Change the engine

Read the [architecture](docs/architecture.md) and run `blood test`, `blood build --opt 1` and `blood run tests/acceptance.blood`. Use a clean workspace. Include a regression test, a permission review and any migration steps. The [acceptance suite](tests/acceptance.blood) installs adapters after compilation, checks results through both interfaces and rejects tampered definitions. Keep changes to shared Blood files synchronized with companion repos. Review all staged changes for private data and follow [security guidance](SECURITY.md).
