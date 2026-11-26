# Xiaomi MiTV-MOOR2 (venom, MediaTek m7632)

[Español](README.es.md)

Android TV 11 with the Google TV interface (`com.google.android.apps.tv.launcherx`), EU firmware
`RTM5.220609.003.2674`, 1.8 GB RAM, Wi-Fi. Identified by `ro.product.model=MiTV-MOOR2`.

**Status:** in progress. The profile starts from cleanyourtv's
[`examples/xiaomi-mitv-moor2`](https://github.com/Gathin23/cleanyourtv/tree/main/examples/xiaomi-mitv-moor2), tested
on five TVs (MOOR2, MOOR4, MOOR6) with this same firmware.

## What it does

- **`packages.remove`:** Xiaomi telemetry, the ad row and PatchWall's content rows, the store demo and dead weight.
- **`packages.caution`** (only with `--include-caution`): Xiaomi's app updater, Mi Cast and Miracast, and
  preinstalled apps the owner may use.
- **`settings.conf`:** half-length animations and no background Wi-Fi scans.

## Quirks of this model

- **Inputs live in the Live TV app:** `com.mitv.livetv` owns the HDMI switcher, so it is protected.
- **PatchWall comes back:** `com.xiaomi.mitv.updateservice` installs PatchWall and the Mi rows, and an update
  re-enables a disabled package. Disable it too (`packages.caution`), or run `--action debloat` again.
- **The setup wizard claims Home:** with a third-party launcher, `com.google.android.tungsten.setupwraith` must be
  disabled, but on this TV it owns saved Wi-Fi networks. Forget and re-join that network first.
- **Remote keys:** Settings, Input and the Xiaomi TV key go to `com.xiaomi.android.tvsetup.partnercustomizer`;
  YouTube (`KEYCODE_BUTTON_3`, 190) goes to launcherx only.
