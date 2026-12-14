# Xiaomi MiTV-MOOR2 (venom, MediaTek m7632)

[Español](README.es.md)

Android TV 11 with the Google TV interface (`com.google.android.apps.tv.launcherx`), EU firmware
`RTM5.220609.003.2674`, 1.8 GB RAM, Wi-Fi. Identified by `ro.product.model=MiTV-MOOR2`.

**Status:** in progress. The profile starts from cleanyourtv's
[`examples/xiaomi-mitv-moor2`](https://github.com/Gathin23/cleanyourtv/tree/main/examples/xiaomi-mitv-moor2), tested
on five TVs (MOOR2, MOOR4, MOOR6) with this same firmware.

## What it does

- **`packages.remove`:** Xiaomi telemetry, the ad row and PatchWall's content rows, the store demo and dead weight.
- **`packages.caution`** (only with `--include-caution`): Xiaomi's app updater, Mi Cast and Miracast,
  unused preinstalled apps, voice (`katniss` and the Assistant: no voice search or dictation) and, with the clean
  launcher, the Google TV home.
- **`settings.conf`:** half-length animations, no background Wi-Fi scans, ControlD private DNS (p2, ads and trackers)
  and the launcher's clock as the screensaver.
- **Clean launcher** (`run.py launcher`, `launcher/config.json`): replaces the Google TV home (`launcherx`, disabled
  together with `setupwraith` from `packages.caution`). One row with TV, Netflix, Prime Video, Disney+, Max,
  Crunchyroll, YouTube and Steam Link, with the weather and time on top. Google TV's recommendations and its Continue
  watching row go; on this model that row is not in the local provider.
- **This week's training** (`training_app`): the strip of seven days from garmin-coach under the clock; the Training
  tile in the App library opens the whole week. Set it up with `run.py training --profile xiaomi-mitv-moor2-m7632`.
- **`remap.conf`:** the launcher's remote helpers (`HomeKeyService` and `InputKeyService`). Tested with the remote:
  Home, Settings, Input, YouTube (190) and Netflix work.

## Back to the Google TV home

```bash
uv run run.py engine --profile xiaomi-mitv-moor2-m7632 --action rollback --from 20261127-183621   # the run that disabled launcherx
```

It re-enables `launcherx` and `setupwraith`. Do it before a factory reset too.

## Quirks of this model

- **Inputs live in the Live TV app:** `com.mitv.livetv` owns the HDMI switcher, so it is protected.
- **PatchWall comes back:** `com.xiaomi.mitv.updateservice` installs PatchWall and the Mi rows, and an update
  re-enables a disabled package. Disable it too (`packages.caution`), or run `--action debloat` again.
- **The setup wizard claims Home:** with a third-party launcher, `com.google.android.tungsten.setupwraith` must be
  disabled. On this TV it owned a hidden network saved during first setup and never used; it was forgotten first
  (`cmd wifi forget-network`) and the Wi-Fi in use stayed up.
- **Remote keys:** Settings, Input and the Xiaomi TV key go to `com.xiaomi.android.tvsetup.partnercustomizer`;
  YouTube (`KEYCODE_BUTTON_3`, 190) goes to launcherx only. Without launcherx, the launcher's helpers take them.
- **Held volume:** with the helpers filtering keys it stepped once per press, and they never see the volume keys
  (`consume_volume_keys` does not help). With `volume_pauses_filter` the first press moves one step and, for the next
  4 s, holding repeats as usual; the remapped buttons do not answer during that time.
- **Game controllers:** with the helpers filtering keys, Steam Link showed two PlayStation controllers as connected
  but ignored their buttons. With `gamepad_passthrough` the helpers stop filtering while a game controller is
  connected (tested with both controllers); Settings, Input and YouTube on the remote do nothing until the
  controllers are switched off.
