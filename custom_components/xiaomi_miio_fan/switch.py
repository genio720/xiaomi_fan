"""Expose the Standing Fan 2 oscillation switch on the device page."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .controls import FanControl, get_fan

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Add the oscillation switch."""
    if (fan := get_fan(entry)) is not None:
        async_add_entities([OscillationSwitch(fan, entry.entry_id, "oscillation")])


class OscillationSwitch(FanControl, SwitchEntity):
    """Turn the fan's oscillation on or off."""

    _attr_icon = "mdi:swap-horizontal"

    @property
    def is_on(self) -> bool | None:
        """Return the oscillation state reported by the fan."""
        return self._fan.oscillating

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Start oscillating."""
        await self._async_apply(
            self._fan.async_oscillate(True), lambda: self.is_on is True
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stop oscillating."""
        await self._async_apply(
            self._fan.async_oscillate(False), lambda: self.is_on is False
        )
