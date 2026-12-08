"""Expose wind mode and speed levels on the Standing Fan 2 device page."""

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_MODE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .controls import FanControl, get_fan
from .fan import SPEED_OFF

WIND_MODES = {"normal": "direct", "nature": "ambient"}
PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Add the wind mode and speed-level selectors."""
    if (fan := get_fan(entry)) is not None:
        async_add_entities(
            [
                WindModeSelect(fan, entry.entry_id, "wind_mode"),
                SpeedLevelSelect(fan, entry.entry_id, "speed_level"),
            ]
        )


class WindModeSelect(FanControl, SelectEntity):
    """Select direct or ambient wind independently of the speed."""

    _attr_options = list(WIND_MODES.values())
    _attr_icon = "mdi:weather-windy"

    @property
    def current_option(self) -> str | None:
        """Translate the mode last reported by the fan."""
        mode = self._fan.extra_state_attributes.get(ATTR_MODE)
        return WIND_MODES.get(mode.casefold()) if isinstance(mode, str) else None

    async def async_select_option(self, option: str) -> None:
        """Set the requested wind mode."""
        if option == "ambient":
            await self._async_apply(
                self._fan.async_set_natural_mode_on(),
                lambda: self.current_option == option,
            )
        else:
            await self._async_apply(
                self._fan.async_set_natural_mode_off(),
                lambda: self.current_option == option,
            )


class SpeedLevelSelect(FanControl, SelectEntity):
    """Expose the fan's preset levels as a selector on the device page."""

    _attr_icon = "mdi:fan"

    @property
    def options(self) -> list[str]:
        """Return the preset levels of the existing fan."""
        return [level for level in (self._fan.preset_modes or []) if level != SPEED_OFF]

    @property
    def current_option(self) -> str | None:
        """Return the active speed level when the fan reports one."""
        mode = self._fan.preset_mode
        return mode if mode in self.options else None

    async def async_select_option(self, option: str) -> None:
        """Set the requested preset level."""
        await self._async_apply(
            self._fan.async_set_preset_mode(option),
            lambda: self.current_option == option,
        )
