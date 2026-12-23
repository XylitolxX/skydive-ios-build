#!/usr/bin/env python3
"""Patch JuanQuenga/skydive-ios into a free-account (Personal Team) build.

A free Apple ID cannot sign the Network Extensions / Packet Tunnel
capability, so this variant:
  * removes the embedded GlideTunnel packet-tunnel extension target,
  * removes the host app's Network Extension entitlement,
  * never tries to start the embedded tunnel at runtime, and instead
    relies on the external LocalDevVPN app, which provides the same
    10.7.0.1 loopback route the app already targets,
  * sets a unique bundle ID so free signing tools keep a stable ID
    (the continued-processing background task identifier in Info.plist
    is derived from the bundle ID).
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
BUNDLE_ID = "com.moabd58.skydive"


def edit(relpath, transform):
    path = root / relpath
    text = path.read_text(encoding="utf-8")
    new = transform(text)
    if new == text:
        raise SystemExit(f"patch made no change to {relpath}")
    path.write_text(new, encoding="utf-8")
    print(f"patched {relpath}")


def must_replace(text, old, new, label):
    if old not in text:
        raise SystemExit(f"expected text not found: {label}")
    return text.replace(old, new, 1)


# --- project.yml: drop the packet-tunnel extension + host entitlement ---
def patch_project(text):
    # Remove the whole GlideTunnel target block (line-based; a regex over
    # indented blocks backtracks badly here).
    lines = text.splitlines(keepends=True)
    out, skipping, removed = [], False, 0
    for line in lines:
        if line == "  GlideTunnel:\n":
            skipping, removed = True, removed + 1
            continue
        if skipping and line == "  SkydiveActivity:\n":
            skipping = False
        if not skipping:
            out.append(line)
    if removed != 1 or skipping:
        raise SystemExit(f"GlideTunnel target block not removed (removed={removed})")
    text = "".join(out)
    # Remove its embed dependency from the app target.
    text = must_replace(
        text,
        "      - target: GlideTunnel\n        embed: true\n",
        "",
        "GlideTunnel dependency",
    )
    # Remove the host Network Extension entitlement.
    text = must_replace(
        text,
        "        CODE_SIGN_ENTITLEMENTS: Templates/EmbeddedTunnel/Host.entitlements\n",
        "",
        "host entitlements",
    )
    if "GlideTunnel" in text or "Host.entitlements" in text:
        raise SystemExit("project.yml still references the embedded tunnel")
    return text


edit("project.yml", patch_project)

# --- Bundle ID ---
edit(
    "Config/Project.xcconfig",
    lambda t: must_replace(
        t,
        "PROBE_BUNDLE_ID = com.raynan.celluse",
        f"PROBE_BUNDLE_ID = {BUNDLE_ID}",
        "bundle id",
    ),
)

# --- Runtime: do not start the embedded tunnel; LocalDevVPN provides it ---
edit(
    "Examples/CellUseDemo/GlideReconnect.swift",
    lambda t: must_replace(
        t,
        '        do { try await localConnection.connect(displayName:"Skydive") }\n'
        "        catch { try Task.checkCancellation(); throw GlideReconnectError.tunnel }\n",
        "        // Free-account build: LocalDevVPN must already be connected;\n"
        "        // it provides the 10.7.0.1 route this app targets.\n",
        "reconnect tunnel connect",
    ),
)


def patch_setup(text):
    text = must_replace(
        text,
        '            do { try await model.localConnection.connect(displayName:"Skydive") }\n'
        "            catch {\n"
        '                if !Task.isCancelled { fail("Allow Skydive to add a VPN configuration. If another VPN is active, pause it first.") }\n'
        "                return\n"
        "            }\n",
        "            // Free-account build: the tunnel comes from LocalDevVPN,\n"
        "            // which the user connects before starting setup.\n",
        "setup tunnel connect",
    )
    text = must_replace(
        text,
        "else if model.localConnection.status == .connected && model.initialized && !model.hasSession {",
        "else if model.initialized && !model.hasSession {",
        "setup onAppear tunnel status",
    )
    text = must_replace(
        text,
        'item("shield","VPN configuration","Tap Allow to connect Skydive to this phone. This can replace another active VPN. Your regular internet traffic stays outside Skydive.")',
        'item("shield","LocalDevVPN","Open LocalDevVPN and tap Connect before you continue. Keep it connected while Skydive controls this iPhone.")',
        "setup VPN instructions",
    )
    return text


edit("Examples/CellUseDemo/PhoneSetup.swift", patch_setup)
print("free-account patch complete")

# --- i18n: apply multi-language patch (7 languages + in-app switcher) ---
import subprocess
_patch = pathlib.Path(__file__).resolve().parent / "skydive-i18n.patch"
subprocess.run(["git", "-C", str(root), "apply", str(_patch)], check=True)
print("i18n patch applied")
