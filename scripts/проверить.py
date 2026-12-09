#!/usr/bin/env python3
"""Проверяет WGT, совпадение с исходниками и релизные инварианты."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import re

root=Path(__file__).resolve().parent.parent
xml=ET.parse(root/"config.xml").getroot()
version=xml.attrib["version"]
wgt=root/f"AniLiberty-TV-{version}.wgt"
sources={
    "config.xml", "index.html", "app.js", "style.css",
    "card-layout.css", "card-layout.js", "service/preview-service.js",
    "icon.png", "poster.png", "title-placeholder.png", "episode-placeholder.png",
    "sync-icons/error.svg", "sync-icons/guest.svg", "sync-icons/partial.svg",
    "sync-icons/receiving.svg", "sync-icons/sending.svg", "sync-icons/synced.svg",
    "sync-icons/waiting.svg", "registration-qr.png",
}
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
    raise SystemExit("Неверный формат версии в config.xml")
if xml.attrib.get("id")!="http://local.example/aniliberty7r4m9w":
    raise SystemExit("Неверный Widget ID")
app=xml.find("{http://tizen.org/ns/widgets}application")
if app is None or app.get("required_version")!="6.0":
    raise SystemExit("Неверная минимальная версия Tizen")
if app.get("id")!="anil7r4m9w.AniLibertyTV" or app.get("package")!="anil7r4m9w":
    raise SystemExit("Неверный Application ID или Package ID")
with ZipFile(wgt) as archive:
    if archive.testzip() is not None or set(archive.namelist())!=sources:
        raise SystemExit("Неверный состав или повреждение WGT")
    for name in sources:
        if archive.read(name)!=(root/name).read_bytes():
            raise SystemExit(f"Несовпадение исходников и WGT: {name}")
    html=archive.read("index.html")
    js=archive.read("app.js")
    for s in (b"card-layout.css", b"card-layout.js", b'sync-icons/guest.svg'):
        if s not in html:
            raise SystemExit(f"Отсутствует подключение {s!r}")
    for s in (b"function finishStartupSync",b"setSamsungScreenSaver",b"getCurrentStreamInfo",b"clearPlaybackError"):
        if s not in js:
            raise SystemExit(f"Неверная настройка: {s!r}")
    if b"STARTUP_MIN_DISPLAY_MS" in js or b"startupSyncRevealTimer" in js:
        raise SystemExit("Осталось искусственное ожидание стартовой заставки")
    for marker in (b"oledProtector", b"OLED_IDLE_MS", b"scheduleOledIdle"):
        if marker in html or marker in js or marker in archive.read("style.css"):
            raise SystemExit(f"Остался код встроенной заставки: {marker!r}")
    if any(name.startswith(("author-signature","signature")) for name in archive.namelist()):
        raise SystemExit("Неожиданная подпись в неподписанном WGT")
print("Проверка пройдена.")
