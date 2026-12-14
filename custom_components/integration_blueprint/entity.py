"""IntegrationBlueprintEntity class."""

from typing import TYPE_CHECKING

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION
from .coordinator import IntegrationBlueprintDataUpdateCoordinator

if TYPE_CHECKING:
    from homeassistant.helpers.entity import EntityDescription


# NOTE: avoid Recorder database bloat in `extra_state_attributes`. Prefer
# dedicated diagnostic `SensorEntity` instances over cramming data into
# attributes, and never store volatile timestamps or counters in attributes.
# If an entity must expose non-historical attributes, exclude them from the
# Recorder by defining `_unrecorded_attributes = frozenset({"attr_name"})` as
# a class attribute on the entity subclass (never on `self` in `__init__`, as
# Home Assistant computes unrecorded attributes in `__init_subclass__`).
class IntegrationBlueprintEntity(
    CoordinatorEntity[IntegrationBlueprintDataUpdateCoordinator]
):
    """IntegrationBlueprintEntity class."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: IntegrationBlueprintDataUpdateCoordinator,
        entity_description: EntityDescription,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{entity_description.key}"
        )
        # NOTE: only `identifiers` is set here. Once your API exposes device
        # metadata, add `manufacturer`, `model`, `sw_version`, `hw_version` and
        # `configuration_url` — this enriches the device card and unlocks
        # update entities (sw_version is required for those).
        # https://developers.home-assistant.io/docs/device_registry_index
        self._attr_device_info = DeviceInfo(
            identifiers={
                (
                    coordinator.config_entry.domain,
                    coordinator.config_entry.entry_id,
                ),
            },
        )
