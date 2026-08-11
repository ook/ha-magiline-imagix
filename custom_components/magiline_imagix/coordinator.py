"""Data update coordinator for the Magiline iMagix integration."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

from aiohttp import ClientError

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, INFO_PATH

_LOGGER = logging.getLogger(__name__)

REQUEST_TIMEOUT = 10


class ImagixCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Poll the iMagix controller's local read-only info endpoint."""

    def __init__(self, hass: HomeAssistant, host: str, port: int, scan_interval: int) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self._session = async_get_clientsession(hass)
        self._url = f"http://{host}:{port}{INFO_PATH}"

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                async with self._session.get(self._url) as resp:
                    resp.raise_for_status()
                    return await resp.json(content_type=None)
        except (ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error communicating with iMagix controller: {err}") from err
