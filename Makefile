.PHONY: build test live bundle setup

build:
	blood check
	blood build --opt 1

setup:
	blood --version
	blood check

test: build
	blood test
	sh tests/acceptance.sh

live: build
	./bloodlink loop

bundle: test
	mkdir -p dist
	tar -czf dist/bloodlink-linux-x86_64.tar.gz bloodlink bloodlink-mcp catalog examples skills schemas README.md docs REGISTRY.md WORKFLOW.md SECURITY.md CONTRIBUTING.md CHANGELOG.md .mcp.json
	cd dist && sha256sum bloodlink-linux-x86_64.tar.gz > SHA256SUMS
