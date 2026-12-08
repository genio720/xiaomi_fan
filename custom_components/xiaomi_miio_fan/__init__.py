"""Xiaomi Mi Smart Fan platform."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

CONTROL_PLATFORMS = (Platform.NUMBER, Platform.SWITCH, Platform.SELECT, Platform.BUTTON)
PLATFORMS = (Platform.FAN, *CONTROL_PLATFORMS)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a fan configured through the UI."""
    # The controls follow the fan entity created by the first platform.
    await hass.config_entries.async_forward_entry_setups(entry, (Platform.FAN,))
    await hass.config_entries.async_forward_entry_setups(entry, CONTROL_PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a fan configured through the UI."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
