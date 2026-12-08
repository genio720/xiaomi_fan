"""Expose direction buttons on Standing Fan 2 variants that support them."""

from homeassistant.components.button import ButtonEntity
from homeassistant.components.fan import FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .controls import FanControl, StandingFan2, get_fan

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Add direction controls for fans with the standard direction action."""
    if (
        fan := get_fan(entry)
    ) is not None and fan.supported_features & FanEntityFeature.DIRECTION:
        async_add_entities(
            [
                FanDirectionButton(fan, entry.entry_id, "left"),
                FanDirectionButton(fan, entry.entry_id, "right"),
            ]
        )


class FanDirectionButton(FanControl, ButtonEntity):
    """Move the fan head a step in the selected direction."""

    def __init__(self, fan: StandingFan2, entry_id: str, direction: str) -> None:
        """Store the direction of this button."""
        super().__init__(fan, entry_id, f"turn_{direction}")
        self._direction = direction
        self._attr_icon = f"mdi:rotate-{direction}"

    async def async_press(self) -> None:
        """Move the head and refresh oscillation state if it stopped."""
        await self._fan.async_set_direction(self._direction)
        await self._fan.async_update_ha_state(force_refresh=True)
