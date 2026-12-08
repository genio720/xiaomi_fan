"""Expose the Standing Fan 2 speed slider on the device page."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .controls import FanControl, get_fan

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Add the fan speed slider."""
    if (fan := get_fan(entry)) is not None:
        async_add_entities([FanSpeedNumber(fan, entry.entry_id, "speed")])


class FanSpeedNumber(FanControl, NumberEntity):
    """Adjust the fan speed in percent."""

    _attr_native_min_value = 1
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:fan"

    @property
    def native_value(self) -> int | None:
        """Return the last reported speed when it is in range."""
        return self._fan.percentage or None

    async def async_set_native_value(self, value: float) -> None:
        """Set the fan speed."""
        percentage = round(value)
        await self._async_apply(
            self._fan.async_set_percentage(percentage),
            lambda: self.native_value == percentage,
        )
