"""Shared state and commands for the Standing Fan 2 device controls."""

from asyncio import sleep
from collections.abc import Awaitable, Callable
from typing import TypeAlias

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_STATE_CHANGED, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, EventStateChangedData, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import Entity

from .fan import (
    CONF_MODEL,
    DOMAIN,
    MODEL_FAN_P18,
    MODEL_FAN_P30,
    MODEL_FAN_XIAOMI_P30,
    XiaomiFanMiot,
    XiaomiFanXiaomiP30,
)

STANDING_FAN_2_MODELS = (MODEL_FAN_P18, MODEL_FAN_P30, MODEL_FAN_XIAOMI_P30)
StandingFan2: TypeAlias = XiaomiFanMiot | XiaomiFanXiaomiP30


def get_fan(entry: ConfigEntry) -> StandingFan2 | None:
    """Return the registered fan for supported UI-configured devices."""
    fan = getattr(entry, "runtime_data", None)
    if entry.data[CONF_MODEL] in STANDING_FAN_2_MODELS and isinstance(
        fan, (XiaomiFanMiot, XiaomiFanXiaomiP30)
    ):
        return fan
    return None


class FanControl(Entity):
    """Expose a control on the same device, using the fan's reported state."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, fan: StandingFan2, entry_id: str, key: str) -> None:
        """Associate the control with the existing fan and device."""
        self._fan = fan
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = fan.device_info

    @property
    def available(self) -> bool:
        """Return whether the fan has a usable state."""
        entity_id = getattr(self._fan, "entity_id", None)
        state = self.hass.states.get(entity_id) if entity_id is not None else None
        return state is not None and state.state not in (
            STATE_UNAVAILABLE,
            STATE_UNKNOWN,
        )

    async def async_added_to_hass(self) -> None:
        """Follow fan updates without polling the hardware separately."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self.hass.bus.async_listen(
                EVENT_STATE_CHANGED,
                self._async_fan_state_changed,
                event_filter=self._is_fan_state_change,
            )
        )

    @callback
    def _is_fan_state_change(self, event_data: EventStateChangedData) -> bool:
        """Match the linked fan by its current entity ID."""
        return event_data["entity_id"] == getattr(self._fan, "entity_id", None)

    @callback
    def _async_fan_state_changed(self, event: Event[EventStateChangedData]) -> None:
        """Refresh the control when the fan reports a new state."""
        self.async_write_ha_state()

    async def _async_apply(
        self, action: Awaitable[None], is_confirmed: Callable[[], bool]
    ) -> None:
        """Send a command and refresh until the device reports its new state."""
        await action
        await self._fan.async_update_ha_state(force_refresh=True)
        if self._fan.available and not is_confirmed():
            # A power change can skip one refresh while the device settles.
            await sleep(0.25)
            await self._fan.async_update_ha_state(force_refresh=True)
        if not self._fan.available or not is_confirmed():
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="control_unconfirmed"
            )
