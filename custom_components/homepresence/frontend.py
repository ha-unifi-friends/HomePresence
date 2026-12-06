"""Serve the floor plan card from the integration itself and load it in the frontend (no separate card to install)."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import DOMAIN

LOGGER = logging.getLogger(__package__)

CARD_FILE = "homepresence-floor-card.js"
URL_BASE = f"/{DOMAIN}_files"
CARD_URL = f"{URL_BASE}/{CARD_FILE}"
DATA_REGISTERED = f"{DOMAIN}_frontend"


async def async_register_card(hass: HomeAssistant) -> None:
    """Static path for the card file, and the file as an extra frontend module (works for every dashboard mode).

    Without the HTTP or frontend component (tests, minimal installs) there is nothing to serve – that is fine."""
    if hass.data.get(DATA_REGISTERED) or getattr(hass, "http", None) is None:
        return
    from homeassistant.components.http import StaticPathConfig  # noqa: PLC0415

    hass.data[DATA_REGISTERED] = True
    path = Path(__file__).parent / "frontend" / CARD_FILE
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(path), False)])
    if "frontend" not in hass.config.components:
        return
    from homeassistant.components.frontend import add_extra_js_url  # noqa: PLC0415

    version = (await async_get_integration(hass, DOMAIN)).version
    add_extra_js_url(hass, f"{CARD_URL}?v={version}")
    LOGGER.debug("Floor plan card served at %s", CARD_URL)
