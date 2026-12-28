# Contributing to bloodlink

[Runtime](https://github.com/mrdulasolutions/bloodlink) · [SDK](https://github.com/mrdulasolutions/bloodlink-sdk) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry)

Choose the runtime for live device behavior, the SDK for drafting and testing, and the registry for public catalog entries. The runtime bundles compatible copies of the SDK and registry helpers. When changing a shared interface, link the corresponding updates and test both checkouts.

## Before opening a pull request

Follow the [setup guide](README.md) in a clean checkout. Use a topic branch and run the same checks as [CI](.github/workflows/checks.yml).

```sh
make setup
make test
```

Explain the supported device and transport. Include synthetic fixtures, failure behavior and a permission review. For hardware changes, describe which reads you verified and what remains untested. Run `make live` only with a device you have permission to use.

Review `git diff --cached` before pushing. Replace real addresses, recordings and device logs with synthetic data. Do not commit .local, credentials, access grants, virtual environments or private device profiles.

## Review

Describe the user-visible change, the tests you ran and any remaining limitations. Link related pull requests in the other repos. Keep security reports private using [these instructions](SECURITY.md).
