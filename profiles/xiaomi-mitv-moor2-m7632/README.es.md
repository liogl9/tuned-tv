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
- **`packages.caution`** (solo con `--include-caution`): el actualizador de apps de Xiaomi, Mi Cast y Miracast, y
  apps preinstaladas que el dueño puede usar.
- **`settings.conf`:** animaciones a la mitad y sin escaneos de wifi en segundo plano.

## Rarezas de este modelo

- **Las entradas viven en la app de TV:** `com.mitv.livetv` es el selector de HDMI, así que está protegida.
- **PatchWall vuelve:** `com.xiaomi.mitv.updateservice` instala PatchWall y las filas de Mi, y al actualizar un
  paquete deshabilitado lo vuelve a activar. Deshabilítalo también (`packages.caution`) o lanza `--action debloat`
  otra vez.
- **El asistente de configuración reclama el inicio:** con un launcher de terceros hay que deshabilitar
  `com.google.android.tungsten.setupwraith`, pero en esta tele es dueño de redes wifi guardadas. Antes hay que olvidar
  esa red y volver a unirse a ella.
- **Botones del mando:** Ajustes, Input y el botón Xiaomi TV van a `com.xiaomi.android.tvsetup.partnercustomizer`;
  YouTube (`KEYCODE_BUTTON_3`, 190) solo va a launcherx.
