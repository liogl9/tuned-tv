# Xiaomi MiTV-MOOR2 (venom, MediaTek m7632)

[English](README.md)

Android TV 11 con la interfaz de Google TV (`com.google.android.apps.tv.launcherx`), firmware EU
`RTM5.220609.003.2674`, 1,8 GB de RAM, wifi. Se identifica por `ro.product.model=MiTV-MOOR2`.

**Estado:** en curso. El perfil parte de
[`examples/xiaomi-mitv-moor2`](https://github.com/Gathin23/cleanyourtv/tree/main/examples/xiaomi-mitv-moor2) de
cleanyourtv, probado en cinco teles (MOOR2, MOOR4 y MOOR6) con este mismo firmware.

## Qué hace

- **`packages.remove`:** la telemetría de Xiaomi, la fila de anuncios y las filas de contenido de PatchWall, la demo
  de tienda y el relleno.
- **`packages.caution`** (solo con `--include-caution`): el actualizador de apps de Xiaomi, Mi Cast y Miracast,
  apps preinstaladas sin uso, la voz (`katniss` y el Asistente: sin búsqueda por voz ni dictado) y, con el launcher
  limpio, el inicio de Google TV.
- **`settings.conf`:** animaciones a la mitad, sin escaneos de wifi en segundo plano, DNS privado de ControlD (p2,
  anuncios y rastreadores) y el reloj del launcher como salvapantallas.
- **Launcher limpio** (`run.py launcher`, `launcher/config.json`): sustituye al inicio de Google TV (`launcherx`,
  deshabilitado junto con `setupwraith` desde `packages.caution`). Una fila con TV, Netflix, Prime Video, Disney+, Max,
  Crunchyroll, YouTube y Steam Link, y el tiempo y la hora arriba. Se pierden las recomendaciones de Google TV y su
  fila «Seguir viendo», que en este modelo no está en el proveedor local.
- **Los entrenos de la semana** (`training_app`): la tira de siete días de garmin-coach bajo el reloj; el icono
  Entrenos de la biblioteca de apps abre la semana entera. Se configura con
  `run.py training --perfil xiaomi-mitv-moor2-m7632`.
- **`remap.conf`:** los ayudantes del mando del launcher (`HomeKeyService` e `InputKeyService`). Probado con el mando:
  Inicio, Ajustes, Input, YouTube (190) y Netflix funcionan.

## Volver al inicio de Google TV

```bash
uv run run.py motor --profile xiaomi-mitv-moor2-m7632 --action rollback --from 20261127-183621   # el run que deshabilitó launcherx
```

Vuelve a habilitar `launcherx` y `setupwraith`. Hazlo también antes de un restablecimiento de fábrica.

## Rarezas de este modelo

- **Las entradas viven en la app de TV:** `com.mitv.livetv` es el selector de HDMI, así que está protegida.
- **PatchWall vuelve:** `com.xiaomi.mitv.updateservice` instala PatchWall y las filas de Mi, y al actualizar un
  paquete deshabilitado lo vuelve a activar. Deshabilítalo también (`packages.caution`) o lanza `--action debloat`
  otra vez.
- **El asistente de configuración reclama el inicio:** con un launcher de terceros hay que deshabilitar
  `com.google.android.tungsten.setupwraith`. En esta tele era dueño de una red oculta guardada en el primer arranque,
  sin usar; se olvidó antes (`cmd wifi forget-network`) y la wifi en uso siguió sin cortes.
- **Botones del mando:** Ajustes, Input y el botón Xiaomi TV van a `com.xiaomi.android.tvsetup.partnercustomizer`;
  YouTube (`KEYCODE_BUTTON_3`, 190) solo va a launcherx. Sin launcherx, los atienden los ayudantes del launcher.
- **Volumen mantenido:** con los ayudantes filtrando teclas subía de uno en uno, y ellos no ven las teclas de volumen
  (`consume_volume_keys` no sirve). Con `volume_pauses_filter` la primera pulsación mueve un paso y, en los 4 s
  siguientes, mantener repite con normalidad; en ese rato los botones remapeados no responden.
- **Mandos de juego:** con los ayudantes filtrando teclas, Steam Link daba por conectados dos mandos de PlayStation
  pero no hacía caso de sus botones. Con `gamepad_passthrough` los ayudantes dejan de filtrar mientras hay un mando
  de juego conectado (probado con los dos mandos); Ajustes, Input y YouTube del mando de la tele no hacen nada hasta
  apagar los mandos.
