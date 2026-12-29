# From a USB device to a reusable action

Linux already knows the vendor ID, product ID, product label and interface classes of a connected USB peripheral. BloodLink reads these from sysfs. A model-level draft can expose just the fields an agent needs.

## Rehearse offline

```sh
./bloodlink sdk test-file examples/usb/manifest.json examples/usb/fixtures.json
./bloodlink install examples/usb/manifest.json
./bloodlink capabilities desk-inventory
```

[The adapter](../examples/usb/manifest.json) exposes `model.read` and `vendor.read`. Its [synthetic fixtures](../examples/usb/fixtures.json) contain imaginary labels. Passing them verifies the descriptor parser.

## Read your own device

Use the exact selector returned by `./bloodlink devices`. The example below uses a placeholder.

```sh
target='usb:1234:abcd:1-2'
./bloodlink connect label desk-inventory "$target" --only vendor.read,model.read
./bloodlink invoke @label vendor.read
./bloodlink invoke @label model.read
./bloodlink revoke @label
```

The installed definition chooses a field. The runtime checks the selector against the current grant, then reads the descriptor from the OS. A caller cannot pass fixture JSON as a live response. Repeating either invocation after revocation should fail.

## Develop the missing adapter

Run `./bloodlink onboard "$target" usb-1234-abcd` with the selected endpoint and your preferred draft ID. This creates `.local/sdk/usb-1234-abcd/` for the sample IDs, using a synthetic descriptor and no serial number or port. Existing drafts survive subsequent runs. Review the model's public documentation, edit the actions and fixtures, and run `./bloodlink sdk plan usb-1234-abcd`. Use the actual generated ID. Follow the [workflow](../WORKFLOW.md) through research and review.

Moving the device to another USB port changes its selector. Another device of the same model on the same port can reuse that selector. Treat a grant as permission for that port and model, and revoke it when swapping devices.
