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
PANEL_PATH = DOMAIN  # /homepresence
PANEL_ELEMENT = "homepresence-floor-panel"
PANEL_TITLES = {"de": "Grundriss"}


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

    add_extra_js_url(hass, await _module_url(hass))
    LOGGER.debug("Floor plan card served at %s", CARD_URL)


async def _module_url(hass: HomeAssistant) -> str:
    """The card file with the version, so a browser loads a new one after an update (and only once per version)."""
    return f"{CARD_URL}?v={(await async_get_integration(hass, DOMAIN)).version}"


async def async_register_panel(hass: HomeAssistant) -> None:
    """'Floor plan' in the sidebar for admins: the card on a page of its own. Needs the served card file."""
    if not hass.data.get(DATA_REGISTERED):
        return
    from homeassistant.components import panel_custom  # noqa: PLC0415

    async_remove_panel(hass)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_PATH,
        webcomponent_name=PANEL_ELEMENT,
        sidebar_title=PANEL_TITLES.get((hass.config.language or "en")[:2], "Floor plan"),
        sidebar_icon="mdi:floor-plan",
        module_url=await _module_url(hass),
        require_admin=True,
    )


def async_remove_panel(hass: HomeAssistant) -> None:
    if not hass.data.get(DATA_REGISTERED):
        return
    from homeassistant.components import frontend  # noqa: PLC0415

    frontend.async_remove_panel(hass, PANEL_PATH, warn_if_unknown=False)
