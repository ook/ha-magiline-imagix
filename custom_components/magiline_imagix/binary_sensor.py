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
    attributes_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None
    presence_fn: Callable[[dict[str, Any]], bool] | None = None


MODE_LABELS = {0: "auto", 1: "forced_off", 2: "forced_on"}


def _format_planning_ranges(planning: list[dict[str, int]]) -> list[str]:
    """Turn a [{minute, value}] transition list into ['HH:MM-HH:MM', ...] ranges.

    `minute` counts minutes since midnight; `value` is the state (1=on, 0=off)
    that becomes active at that minute. Entries are assumed sorted.
    """
    ranges: list[str] = []
    start: str | None = None
    for entry in planning:
        hour, minute = divmod(entry["minute"], 60)
        timestamp = f"{hour:02d}:{minute:02d}"
        if entry["value"] == 1:
            start = timestamp
        elif start is not None:
            ranges.append(f"{start}-{timestamp}")
            start = None
    return ranges


def _spotlight_attributes(data: dict[str, Any]) -> dict[str, Any]:
    spotlight = data["state"]["spotlight"]
    return {
        "mode": MODE_LABELS.get(spotlight["mode"], spotlight["mode"]),
        "ranges": _format_planning_ranges(spotlight["planning"]),
    }


def _filtration_attributes(data: dict[str, Any]) -> dict[str, Any]:
    # state.pool.inputs.probe{Ph,Orp,Salinity} reflect whether that physical
    # probe is actually wired in — metrics.{ph,orp,salinity} read 0 (never
    # updated) when the probe is absent, so this must be checked per-metric,
    # not assumed from the filtration/treatment module being active.
    inputs = data["state"]["pool"]["inputs"]
    metrics = data["state"]["metrics"]
    attrs: dict[str, Any] = {}
    if inputs.get("probePh"):
        attrs["ph"] = metrics["ph"]
    if inputs.get("probeOrp"):
        attrs["orp"] = metrics["orp"]
    if inputs.get("probeSalinity"):
        attrs["salinity"] = metrics["salinity"]
    return attrs


BINARY_SENSOR_TYPES: tuple[ImagixBinarySensorEntityDescription, ...] = (
    ImagixBinarySensorEntityDescription(
        key="filtration",
        translation_key="filtration",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda data: data["state"]["filtration"]["state"] == 1,
        attributes_fn=_filtration_attributes,
    ),
    ImagixBinarySensorEntityDescription(
        key="spotlight",
        translation_key="spotlight",
        value_fn=lambda data: data["state"]["spotlight"]["state"] == 1,
        attributes_fn=_spotlight_attributes,
        presence_fn=lambda data: data["state"]["spotlight"]["presence"],
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: ImagixCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        ImagixBinarySensor(coordinator, entry, description)
        for description in BINARY_SENSOR_TYPES
        if description.presence_fn is None or description.presence_fn(coordinator.data)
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

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)
