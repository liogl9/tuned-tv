"""run.py training: la dirección y el token de garmin-coach al complemento Training, por adb."""

from __future__ import annotations

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from tvopt import cli
from tvopt.android_tv import training
from tvopt.android_tv.launcher import source
from tvopt.core.log import Fail, Log

ROOT = Path(__file__).resolve().parent.parent
TOKEN = "tvk_" + "a" * 43


def test_base_url() -> None:
    assert training.base_url(" https://Pi.Example.ts.net/ ") == "https://pi.example.ts.net"
    assert training.base_url("https://pi.example.ts.net:8443") == "https://pi.example.ts.net:8443"
    for bad in (
        "http://pi.example.ts.net",
        "https://pi.example.ts.net/tv",
        "https://user@example.com",
        "https://pi.example.ts.net?x=1",
        "https://pi.example.ts.net:99999",
        "https://",
        "https://a b",
        'https://x";reboot;"',
    ):
        assert training.base_url(bad) is None, bad


def test_valid_token() -> None:
    assert training.valid_token(TOKEN)
    assert not training.valid_token("gc_" + "a" * 40)
    assert not training.valid_token("tvk_short")
    assert not training.valid_token("tvk_" + "a" * 30 + " x")


class FakeAdb:
    def __init__(self, installed: bool = True, keeps: bool = True) -> None:
        self.installed = installed
        self.keeps = keeps
        self.saved: dict[str, str] = {}
        self.calls: list[str] = []

    def shell(self, script: str, timeout: float = 120) -> str:
        self.calls.append(script)
        if script.startswith("pm list packages"):
            return f"package:{training.PKG}\n" if self.installed else ""
        if script.startswith("content query"):
            if self.saved:
                return f"Row: 0 configured=1, host={self.saved['url'].removeprefix('https://')}\n"
            return "Row: 0 configured=0, host=\n"
        if script.startswith("content delete"):
            self.saved = {}
        return ""

    def shell_input(self, script: str, data: str, timeout: float = 60) -> tuple[int, str]:
        self.calls.append(script)
        assert data.strip() not in script  # el token nunca va en la orden
        binds = dict(b.split(":", 1) for b in re.findall(r"--bind (\S+)", script))
        if any(":" in v.split(":", 1)[1] for v in binds.values()):
            # Como el content de Android 11: un valor con «:» no vale, y sale con 0.
            return 0, "[ERROR] Binding not well formed"
        if self.keeps:
            host = binds["host"].removeprefix("s:")
            port = binds.get("port", "").removeprefix("i:")
            self.saved = {"url": "https://" + host + (f":{port}" if port else ""), "token": data.strip()}
        return 0, ""


def test_connect_and_forget() -> None:
    adb = FakeAdb()
    training.connect(adb, "https://pi.example.ts.net", TOKEN, Log())  # type: ignore[arg-type]
    assert adb.saved == {"url": "https://pi.example.ts.net", "token": TOKEN}
    assert all(TOKEN not in c for c in adb.calls)
    training.forget(adb, Log())  # type: ignore[arg-type]
    assert adb.saved == {}
    training.connect(adb, "https://pi.example.ts.net:8443", TOKEN, Log())  # type: ignore[arg-type]
    assert adb.saved == {"url": "https://pi.example.ts.net:8443", "token": TOKEN}
    assert any("--bind host:s:pi.example.ts.net --bind port:i:8443 " in c for c in adb.calls)


def test_connect_fails_when_content_prints_an_error() -> None:
    class Refuses(FakeAdb):
        def shell_input(self, script: str, data: str, timeout: float = 60) -> tuple[int, str]:
            return 0, "[ERROR] Binding not well formed: host:s:x"

    with pytest.raises(Fail):
        training.connect(Refuses(), "https://pi.example.ts.net", TOKEN, Log())  # type: ignore[arg-type]


def test_connect_needs_the_add_on_and_checks_it_kept_them() -> None:
    with pytest.raises(Fail):
        training.connect(FakeAdb(installed=False), "https://pi.example.ts.net", TOKEN, Log())  # type: ignore[arg-type]
    with pytest.raises(Fail):
        training.connect(FakeAdb(keeps=False), "https://pi.example.ts.net", TOKEN, Log())  # type: ignore[arg-type]


def _server(status: int, body: dict[str, object]) -> tuple[HTTPServer, str]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            ok = self.headers.get("Authorization") == f"Bearer {TOKEN}"
            self.send_response(status if ok else 401)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

        def log_message(self, format: str, *args: object) -> None:
            pass

    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def test_check_server() -> None:
    srv, url = _server(200, {"days": [{}] * 7})
    try:
        assert training.check_server(url, TOKEN) == "ok"
        assert training.check_server(url, "tvk_" + "b" * 43) == "token"
    finally:
        srv.shutdown()
    srv, url = _server(200, {"days": []})
    try:
        assert training.check_server(url, TOKEN) == "format"
    finally:
        srv.shutdown()


def test_cli_rejects_bad_input(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TV_SERIAL", "192.0.2.1:5555")
    assert cli.main(["training", "--profile", "../etc"]) == 2
    monkeypatch.setenv("GARMIN_TV_TOKEN", TOKEN)
    assert cli.main(["training", "--profile", "xiaomi-mitv-moor2-m7632", "--url", "http://pi.example.ts.net"]) == 2
    monkeypatch.setenv("GARMIN_TV_TOKEN", "nada")
    assert cli.main(["training", "--profile", "xiaomi-mitv-moor2-m7632", "--url", "https://pi.example.ts.net"]) == 2


def test_add_on_is_built_and_the_xiaomi_shows_the_week() -> None:
    src = source.Source.load(ROOT / "launcher")
    assert ("training", training.PKG) in src.addons
    patch = next(p for p in src.patches if "training_app" in p.name)
    text = patch.read_text(encoding="utf-8")
    assert "addons/training/app/src/main/AndroidManifest.xml" in text
    assert 'android:name="com.gathin.tvhome.training"' in text
    config = json.loads((ROOT / "profiles/xiaomi-mitv-moor2-m7632/launcher/config.json").read_text(encoding="utf-8"))
    assert config["training_app"] == training.PKG
    for other in ("fire-tv-4k-max-aftka", "tcl-c845-mt9615"):
        cfg = json.loads((ROOT / f"profiles/{other}/launcher/config.json").read_text(encoding="utf-8"))
        assert training.PKG in cfg["hidden_apps"]
