# Skydive free-account build

Builds an unsigned IPA of [JuanQuenga/skydive-ios](https://github.com/JuanQuenga/skydive-ios)
(pinned commit) on GitHub Actions with Xcode 27, patched so a free Apple
account (Personal Team) can sign it:

- The embedded packet-tunnel extension and the Network Extension
  entitlement are removed, because free accounts cannot sign that
  capability.
- The app no longer starts its own tunnel; connect the external
  **LocalDevVPN** app first, which provides the same `10.7.0.1`
  loopback route.
- Bundle ID is `com.moabd58.skydive`.

The workflow publishes the unsigned IPA as a release asset. Sign and
install it with Sideloadly on Windows using a free Apple ID (signing
lasts 7 days), on an iPhone running iOS 27 with Developer Mode enabled.
Skydive itself is an unofficial project and requires a ChatGPT account
with Skydive access.
