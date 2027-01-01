# Distribute BloodLink on macOS

The optional Mac app uses the sibling CLI. Keep the complete **BloodLink** folder together. Copy it from a verified disk image to a writable location before using it. Installations create local state under that folder.

## Maintainer procedure

Use macOS 15 or later on Apple Silicon with Xcode, Blood 0.0.26, a single valid Developer ID Application signing identity and the matching Apple Developer team’s saved `notarytool` Keychain profile. Run the [source build and integration tests](../README.md#build-from-source) and [desktop build](../README.md#macos-desktop-app) in a clean checkout of the intended commit. Rebuild all three executables just before packaging. They are copied from the checkout and are outside Git. Inspect the reviewed commit and its checks.

```sh
blood run tools/distribute.blood -- sign
```

This stages a Git archive, CLI, lamp simulator and desktop executable. It signs all three with the hardened runtime and secure timestamps, creates and signs a disk image, then verifies it. The image is local and has no notarization ticket at this stage. Do not ship it as notarized.

For distribution, configure a profile interactively with `xcrun notarytool store-credentials PROFILE` if necessary. Keep private credentials in Keychain. Run the following with the profile name in place of `PROFILE`.

```sh
blood run tools/distribute.blood -- notarize PROFILE
```

This creates a fresh signed image, sends it to Apple and waits for acceptance. It requires successful stapling, ticket validation, signature verification and Gatekeeper assessment before producing `*-notarized.dmg`. Only publish the resulting verified image. If Apple rejects a submission, inspect `xcrun notarytool log SUBMISSION_ID --keychain-profile PROFILE` and resolve the reported issue first. Check on a separate Mac after downloading. See [Apple’s notarization guide](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution).
