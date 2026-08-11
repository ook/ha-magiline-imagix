"""Binary sensor entities for the Magiline iMagix integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ImagixCoordinator


@dataclass(frozen=True, kw_only=True)
class ImagixBinarySensorEntityDescription(BinarySensorEntityDescription):
    value_fn: Callable[[dict[str, Any]], bool]


BINARY_SENSOR_TYPES: tuple[ImagixBinarySensorEntityDescription, ...] = (
    ImagixBinarySensorEntityDescription(
        key="filtration",
        translation_key="filtration",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda data: data["state"]["filtration"]["state"] == 1,
    ),
    ImagixBinarySensorEntityDescription(
        key="spotlight",
        translation_key="spotlight",
        value_fn=lambda data: data["state"]["spotlight"]["state"] == 1,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: ImagixCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        ImagixBinarySensor(coordinator, entry, description)
        for description in BINARY_SENSOR_TYPES
    )


class ImagixBinarySensor(CoordinatorEntity[ImagixCoordinator], BinarySensorEntity):
    entity_description: ImagixBinarySensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: ImagixCoordinator,
        entry: ConfigEntry,
        description: ImagixBinarySensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.unique_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            name="Piscine iMagix",
            manufacturer="Magiline",
            model="iMagix",
        )

    @property
    def is_on(self) -> bool:
        return self.entity_description.value_fn(self.coordinator.data)
