"""Config flow for the Magiline iMagix integration."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import voluptuous as vol
from aiohttp import ClientError

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DEFAULT_PORT, DEFAULT_SCAN_INTERVAL, DOMAIN, INFO_PATH

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
    }
)


async def _fetch_system_id(hass, host: str, port: int) -> str:
    session = async_get_clientsession(hass)
    async with asyncio.timeout(10):
        async with session.get(f"http://{host}:{port}{INFO_PATH}") as resp:
            resp.raise_for_status()
            data = await resp.json(content_type=None)
    return data["state"]["system"]["id"]


class MagilineImagixConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Magiline iMagix."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST]
            port = user_input[CONF_PORT]
            try:
                system_id = await _fetch_system_id(self.hass, host, port)
            except (ClientError, TimeoutError, KeyError):
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(system_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Piscine iMagix ({host})",
                    data={CONF_HOST: host, CONF_PORT: port},
                )

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )

    @staticmethod
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> "MagilineImagixOptionsFlow":
        return MagilineImagixOptionsFlow()


class MagilineImagixOptionsFlow(config_entries.OptionsFlow):
    """Handle options (scan interval)."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SCAN_INTERVAL,
                        default=self.config_entry.options.get(
                            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                        ),
                    ): int,
                }
            ),
        )
