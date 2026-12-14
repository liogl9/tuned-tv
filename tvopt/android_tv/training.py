"""La semana de entrenos en la tele: el complemento Training (launcher/patches, addons/training) y garmin-coach.

El complemento pide a garmin-coach /tv/api/week con un token de tele de solo lectura (`garmin-coach tv-token NOMBRE`).
Aquí se le dan la dirección y el token por adb, a su proveedor (solo adb, root y el propio complemento pueden
escribirlos). El token va por la entrada estándar de adb, nunca en la línea de órdenes del ordenador ni en un archivo.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from typing import cast

from tvopt.adb.client import Adb
from tvopt.core.i18n import tr
from tvopt.core.log import Fail, Log

PKG = "io.github.tunedtv.training"
URI = "content://io.github.tunedtv.training.week/config"
_HOST_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?(?::[0-9]{1,5})?$")
_TOKEN_RE = re.compile(r"^tvk_[A-Za-z0-9_-]{20,116}$")


def base_url(raw: str) -> str | None:
    """La dirección normalizada (https, solo host y puerto), o None; la misma regla que el complemento."""
    url = raw.strip().rstrip("/")
    if len(url) > 200 or not url.lower().startswith("https://"):
        return None
    host = url[len("https://") :]
    if not _HOST_RE.match(host):
        return None
    if ":" in host and not 1 <= int(host.split(":", 1)[1]) <= 65535:
        return None
    return "https://" + host.lower()


def valid_token(token: str) -> bool:
    return bool(_TOKEN_RE.match(token))


def check_server(url: str, token: str, timeout: float = 10) -> str:
    """Prueba el token desde el ordenador: «ok», «token» (401), «format» o el error, sin seguir redirecciones."""

    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args: object, **kwargs: object) -> None:
            return None

    req = urllib.request.Request(f"{url}/tv/api/week", headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as r:
            data: object = json.loads(r.read(512 * 1024))
        days = cast("dict[str, object]", data).get("days") if isinstance(data, dict) else None
        return "ok" if isinstance(days, list) and len(cast("list[object]", days)) == 7 else "format"
    except urllib.error.HTTPError as e:
        return "token" if e.code == 401 else f"HTTP {e.code}"
    except (urllib.error.URLError, OSError, ValueError) as e:
        return str(getattr(e, "reason", e))


def installed(adb: Adb) -> bool:
    return f"package:{PKG}" in adb.shell(f"pm list packages {PKG}")


def configured(adb: Adb) -> str | None:
    """El host que tiene el complemento, o None si no tiene servidor."""
    out = adb.shell(f"content query --uri {URI} 2>/dev/null")
    m = re.search(r"configured=1, host=([A-Za-z0-9.:-]+)", out)
    return m.group(1) if m else None


def _binds(url: str) -> str:
    """El host y el puerto por separado: el content de Android 11 no acepta un valor con «:» (https://…, :8443)."""
    host, _, port = url.removeprefix("https://").partition(":")
    return f"--bind host:s:{host}" + (f" --bind port:i:{port}" if port else "")


def connect(adb: Adb, url: str, token: str, log: Log) -> None:
    """Pone la dirección y el token en el complemento y comprueba que los tiene."""
    if not installed(adb):
        raise Fail(1, tr("Falta el complemento Training en la tele: instálalo con run.py launcher --profile <tele>"))
    # El token llega por la entrada estándar; la dirección ya está validada (https y un host, sin comillas).
    script = f'IFS= read -r t; content insert --uri {URI} {_binds(url)} --bind token:s:"$t"'
    rc, out = adb.shell_input(script, token + "\n")
    # content de Android 11 sale con 0 aunque falle: el error solo se ve en la salida («[ERROR] …» o una excepción).
    if rc != 0 or "Exception" in out or "[ERROR]" in out:
        raise Fail(1, tr("La tele no aceptó la dirección y el token: {detail}", detail=out.strip()[:200]))
    host = configured(adb)
    if not host:
        raise Fail(1, tr("El complemento no guardó la dirección y el token"))
    log.ok(tr("La tele ya pide la semana a {host}", host=host))


def forget(adb: Adb, log: Log) -> None:
    if not installed(adb):
        log.ok(tr("El complemento Training no está instalado: no hay nada que olvidar"))
        return
    adb.shell(f"content delete --uri {URI}")
    log.ok(tr("La tele ha olvidado la dirección y el token"))
