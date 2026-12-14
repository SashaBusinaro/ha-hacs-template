"""Switch platform for integration_blueprint."""

from typing import TYPE_CHECKING, Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.exceptions import HomeAssistantError

from .api import IntegrationBlueprintApiClientError
from .entity import IntegrationBlueprintEntity

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

    from .data import IntegrationBlueprintConfigEntry

PARALLEL_UPDATES = 1

ENTITY_DESCRIPTIONS = (
    SwitchEntityDescription(
        key="example_switch",
        translation_key="example_switch",
        icon="mdi:format-quote-close",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001 Unused function argument: `hass`
    entry: IntegrationBlueprintConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the switch platform."""
    async_add_entities(
        IntegrationBlueprintSwitch(
            coordinator=entry.runtime_data.coordinator,
            entity_description=entity_description,
        )
        for entity_description in ENTITY_DESCRIPTIONS
    )


class IntegrationBlueprintSwitch(IntegrationBlueprintEntity, SwitchEntity):
    """integration_blueprint switch class."""

    @property
    def is_on(self) -> bool:
        """Return true if the switch is on."""
        return self.coordinator.data.get("title", "") == "foo"

    async def _async_set_title(self, title: str) -> None:
        """Update the remote title and request a coordinator refresh."""
        try:
            await self.coordinator.client.async_set_title(title)
        except IntegrationBlueprintApiClientError as exception:
            msg = f"Failed to update switch state: {exception}"
            raise HomeAssistantError(msg) from exception
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, **_: Any) -> None:
        """Turn on the switch."""
        await self._async_set_title("foo")

    async def async_turn_off(self, **_: Any) -> None:
        """Turn off the switch."""
        await self._async_set_title("bar")
