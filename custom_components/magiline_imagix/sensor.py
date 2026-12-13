"""Sensor entities for the Magiline iMagix integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ImagixCoordinator, is_filtration_running


@dataclass(frozen=True, kw_only=True)
class ImagixSensorEntityDescription(SensorEntityDescription):
    value_fn: Callable[[dict[str, Any]], Any]
    attributes_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None


def _water_temperature_attributes(data: dict[str, Any]) -> dict[str, Any]:
    # The probe sits in the treatment loop, not the pool itself: it only
    # reads representative water while filtration pushes water past it.
    # With filtration off, `waterTemperature` keeps drifting with the probe
    # housing's own temperature (ambient day/night swings) instead of the
    # pool. `waterTemperatureFlow`/`waterTemperatureFlowDate` are the
    # controller's own last reading taken while water was actually flowing —
    # they freeze the instant filtration stops, giving a built-in
    # "last trustworthy value" independent of our own assumptions.
    metrics = data["state"]["metrics"]
    return {
        "reliable": is_filtration_running(data),
        "last_reliable_value": metrics["waterTemperatureFlow"],
        "last_reliable_at": metrics["waterTemperatureFlowDate"],
    }


SENSOR_TYPES: tuple[ImagixSensorEntityDescription, ...] = (
    ImagixSensorEntityDescription(
        key="water_temperature",
        translation_key="water_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        value_fn=lambda data: data["state"]["metrics"]["waterTemperature"],
        attributes_fn=_water_temperature_attributes,
    ),
    ImagixSensorEntityDescription(
        key="air_temperature",
        translation_key="air_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        value_fn=lambda data: data["state"]["metrics"]["airTemperature"],
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: ImagixCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        ImagixSensor(coordinator, entry, description) for description in SENSOR_TYPES
    )


class ImagixSensor(CoordinatorEntity[ImagixCoordinator], SensorEntity):
    entity_description: ImagixSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: ImagixCoordinator,
        entry: ConfigEntry,
        description: ImagixSensorEntityDescription,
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
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)
