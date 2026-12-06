"""Background images of the floor plan: upload (admins), serving (logged-in users), type check, cleanup."""

from __future__ import annotations

import os
import time

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.homepresence.frontend import EXAMPLE_URL
from custom_components.homepresence.plan_images import URL, cleanup, image_dir, kind_of, referenced

from .test_floorplan import FLOOR, _registry
from .test_integration import _setup

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
SVG = (
    b'<?xml version="1.0"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
    b'<rect width="5" height="5"/></svg>'
)


def _form(data: bytes, name: str = "plan.png") -> aiohttp.FormData:
    form = aiohttp.FormData()
    form.add_field("file", data, filename=name, content_type="application/octet-stream")
    return form


def test_kind_from_content_not_name():
    assert kind_of(PNG) == "png"
    assert kind_of(b"\xff\xd8\xff\xe0" + b"\x00" * 8) == "jpg"
    assert kind_of(b"RIFF\x00\x00\x00\x00WEBPVP8 ") == "webp"
    assert kind_of(b"\xef\xbb\xbf  " + SVG) == "svg"
    assert kind_of(b"<html><body>no</body></html>") is None
    assert kind_of(b"GIF89a") is None


def test_cleanup_keeps_used_and_fresh_files(tmp_path):
    used, old, fresh = "a" * 16 + ".png", "b" * 16 + ".png", "c" * 16 + ".svg"
    for name in (used, old, fresh, "notes.txt"):
        (tmp_path / name).write_bytes(b"x")
    past = time.time() - 3 * 24 * 3600
    for name in (used, old, "notes.txt"):
        os.utime(tmp_path / name, (past, past))
    assert cleanup(tmp_path, {used}) == 1
    assert sorted(f.name for f in tmp_path.iterdir()) == sorted([used, fresh, "notes.txt"])


def test_referenced_by_plans_and_versions():
    url = f"{URL}/{'d' * 16}.svg"
    data = {"floors": {"f": {"background": {"url": url}}, "g": {"background": {"url": "/local/x.png"}}}}
    history = {"f": [{"floor": {"background": {"url": f"{URL}/{'e' * 16}.png"}}}]}
    assert referenced(data, history) == {"d" * 16 + ".svg", "e" * 16 + ".png"}


async def test_upload_serve_and_use_in_plan(
    hass: HomeAssistant, hass_client, hass_read_only_access_token, hass_ws_client, tmp_path
) -> None:
    hass.config.config_dir = str(tmp_path)
    assert await async_setup_component(hass, "http", {})
    floor_id = _registry(hass)
    await _setup(hass)
    admin = await hass_client()

    resp = await admin.post(URL, data=_form(SVG, "plan.svg"))
    assert resp.status == 200, await resp.text()
    url = (await resp.json())["url"]
    assert url.startswith(URL + "/") and url.endswith(".svg")
    assert (image_dir(hass) / url.rsplit("/", 1)[1]).read_bytes() == SVG

    resp = await admin.get(url)
    assert resp.status == 200
    assert resp.headers["Content-Type"].startswith("image/svg+xml")
    assert "sandbox" in resp.headers["Content-Security-Policy"]
    assert await resp.read() == SVG

    viewer = await hass_client(hass_read_only_access_token)
    assert (await viewer.get(url)).status == 200  # everybody may look at the plan
    assert (await viewer.post(URL, data=_form(PNG))).status == 401  # only admins upload
    assert (await admin.post(URL, data=_form(b"<html>no</html>", "x.png"))).status == 400
    assert (await admin.get(f"{URL}/{'0' * 16}.png")).status == 404
    assert (await admin.get(f"{URL}/..%2Fsecrets.yaml")).status in (400, 404)  # never a file outside

    ws = await hass_ws_client(hass)
    floor = {**FLOOR, "background": {"url": url, "scale": 10}}
    await ws.send_json({"id": 1, "type": "homepresence/map/save_floor", "floor_id": floor_id, "floor": floor})
    msg = await ws.receive_json()
    assert msg["success"], msg
    assert msg["result"]["floor"]["background"]["url"] == url
    bad = {**FLOOR, "background": {"url": f"{URL}/../x.png"}}
    await ws.send_json({"id": 2, "type": "homepresence/map/save_floor", "floor_id": floor_id, "floor": bad})
    assert not (await ws.receive_json())["success"]


async def test_upload_needs_login(hass: HomeAssistant, hass_client_no_auth, tmp_path) -> None:
    hass.config.config_dir = str(tmp_path)
    assert await async_setup_component(hass, "http", {})
    await _setup(hass)
    client = await hass_client_no_auth()
    assert (await client.post(URL, data=_form(PNG))).status == 401
    assert (await client.get(f"{URL}/{'0' * 16}.png")).status == 401


async def test_example_svg_is_served(hass: HomeAssistant, hass_client) -> None:
    assert await async_setup_component(hass, "http", {})
    await _setup(hass)
    resp = await (await hass_client()).get(EXAMPLE_URL)
    assert resp.status == 200
    text = await resp.text()
    assert 'data-hp="outline"' in text and 'data-hp="scale"' in text and "INSTRUCTIONS FOR AN AI ASSISTANT" in text
