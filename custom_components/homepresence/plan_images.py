"""Background images of the floor plan: uploaded in the editor, kept in `.storage/homepresence_plans`.

Unlike `/local/…` they are not public: serving needs a logged-in user (the card fetches them with its token),
uploading needs an admin. A file is named by its content hash; files no plan and no version refers to are removed.
SVG files are served as images only (sandboxed, no scripts) – the card shows them in an <img>/<image>.
"""

from __future__ import annotations

import hashlib
import logging
import re
import time
from http import HTTPStatus
from pathlib import Path
from typing import Any

from aiohttp import web
from homeassistant.components.http import KEY_HASS_USER, HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN

LOGGER = logging.getLogger(__package__)

URL = f"/api/{DOMAIN}/plan_image"
MAX_BYTES = 10 * 1024 * 1024
UNSAVED_GRACE_S = 24 * 3600  # an upload not saved in a plan yet is kept this long
NAME = re.compile(r"^[0-9a-f]{16}\.(png|jpg|webp|svg)$")
URL_RE = re.compile(rf"^{re.escape(URL)}/[0-9a-f]{{16}}\.(png|jpg|webp|svg)$")
TYPES = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp", "svg": "image/svg+xml"}
HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; img-src data:; sandbox",
    "Cache-Control": "private, max-age=86400",
}


def image_dir(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(".storage", f"{DOMAIN}_plans"))


def kind_of(data: bytes) -> str | None:
    """The image type from the file's first bytes – the name or the browser's claim does not count."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    head = data[:4096].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    if head.startswith(b"<") and b"<svg" in head:
        return "svg"
    return None


def referenced(data: dict[str, Any], history: dict[str, list[dict[str, Any]]]) -> set[str]:
    """File names of all background images still in use (current plans and their versions)."""
    floors = list(data.get("floors", {}).values())
    floors += [v["floor"] for versions in history.values() for v in versions]
    out = set()
    for floor in floors:
        url = (floor.get("background") or {}).get("url") or ""
        if URL_RE.match(url):
            out.add(url.rsplit("/", 1)[1])
    return out


def cleanup(directory: Path, keep: set[str], *, grace: float = UNSAVED_GRACE_S) -> int:
    """Remove images nothing refers to any more (runs in the executor).

    A fresh upload may belong to a plan that is still being edited, so files younger than `grace` stay."""
    removed = 0
    if not directory.is_dir():
        return 0
    now = time.time()
    for f in directory.iterdir():
        if NAME.match(f.name) and f.name not in keep and now - f.stat().st_mtime > grace:
            f.unlink(missing_ok=True)
            removed += 1
    return removed


def _write(directory: Path, name: str, data: bytes) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    if not path.exists():
        path.write_bytes(data)


class PlanImageUploadView(HomeAssistantView):
    """POST multipart `file` → `{"url": "/api/homepresence/plan_image/<hash>.<ext>"}` (admins only)."""

    url = URL
    name = f"api:{DOMAIN}:plan_image:upload"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        hass: HomeAssistant = request.app["hass"]
        user = request[KEY_HASS_USER]
        if not user.is_admin:
            return self.json_message("admins only", HTTPStatus.UNAUTHORIZED)
        if request.content_length and request.content_length > MAX_BYTES + 4096:
            return self.json_message("image too large (max 10 MB)", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        reader = await request.multipart()
        data = b""
        while (part := await reader.next()) is not None:
            if getattr(part, "name", None) != "file":
                continue
            chunks = []
            size = 0
            while chunk := await part.read_chunk():
                size += len(chunk)
                if size > MAX_BYTES:
                    return self.json_message("image too large (max 10 MB)", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
                chunks.append(chunk)
            data = b"".join(chunks)
            break
        kind = kind_of(data) if data else None
        if kind is None:
            return self.json_message("not a PNG, JPEG, WebP or SVG image", HTTPStatus.BAD_REQUEST)
        name = f"{hashlib.sha256(data).hexdigest()[:16]}.{kind}"
        await hass.async_add_executor_job(_write, image_dir(hass), name, data)
        LOGGER.debug("Floor plan image stored: %s (%d bytes)", name, len(data))
        return self.json({"url": f"{URL}/{name}"})


class PlanImageView(HomeAssistantView):
    """GET one stored image (any logged-in user – everybody may look at the plan)."""

    url = URL + "/{name}"
    name = f"api:{DOMAIN}:plan_image"
    requires_auth = True

    async def get(self, request: web.Request, name: str) -> web.StreamResponse:
        hass: HomeAssistant = request.app["hass"]
        if not NAME.match(name):
            return self.json_message("not found", HTTPStatus.NOT_FOUND)
        path = image_dir(hass) / name
        if not await hass.async_add_executor_job(path.is_file):
            return self.json_message("not found", HTTPStatus.NOT_FOUND)
        headers = {**HEADERS, "Content-Type": TYPES[name.rsplit(".", 1)[1]]}
        return web.FileResponse(path, headers=headers)


def async_register_views(hass: HomeAssistant) -> None:
    if getattr(hass, "http", None) is None:
        return
    hass.http.register_view(PlanImageUploadView())
    hass.http.register_view(PlanImageView())
