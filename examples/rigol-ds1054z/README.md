# Read a channel scale through an SCPI bridge

A host agent received a request for channel 1 vertical scale on a Rigol DS1054Z. The generic TCP instrument adapter only offered identification. The agent used the [Rigol DS1000Z Programming Guide, chapter 2, pages 2-14 and 2-15](https://www.rigol.com/dam/global/downloads/brochures/en/program-guide/oscilloscopes/DS1000Z_ProgrammingGuide_EN.pdf?t=1760982668513#page=30) to design this single-action [manifest](manifest.json).

The assumed transport is an owner-reviewed TCP bridge that accepts SCPI commands terminated by LF and returns one LF or CRLF line. This example makes no assumption about native TCP support on a particular instrument. The adapter sends only `:CHANnel1:SCALe?` and a newline. It returns the response text unchanged apart from the line ending. Confirm the channel's display unit independently before interpreting a value as volts per division. No settings or unit commands are included.

## Reproduce the tests

From the runtime checkout with Blood 0.0.26 installed, run

```sh
blood build --opt 1 -o bloodlink
./bloodlink sdk test-file examples/rigol-ds1054z/manifest.json examples/rigol-ds1054z/fixtures.json
blood run tests/onboarding.blood
```

The [fixtures](fixtures.json) cover the manual's example value and a synthetic response with CRLF. The [integration test](../../tests/onboarding.blood) creates an isolated workspace. A labeled MCP client starts without a suitable driver, proposes an operation and receives an owner request to build it. It submits the draft, previews the exact command, records the source and attests offline results. It then starts a fresh investigation for that adapter and requests a scoped grant. The local test harness acts as owner for a loopback server. The simulator checks the actual bytes and returns a third value. The harness confirms the outcome, previews four public files and verifies that the private intent, readings and original test data are absent. It declines the contribution, revokes access and checks that the request cannot be replayed. Run `blood run tests/onboarding.blood` in the built runtime checkout to exercise the [goal workflow](../../docs/goals.md).

These checks verify the BloodLink agent workflow and line framing. No physical oscilloscope or firmware was tested. The [agent guide](../../docs/onboarding.md) explains how to check an actual device and request permission.
