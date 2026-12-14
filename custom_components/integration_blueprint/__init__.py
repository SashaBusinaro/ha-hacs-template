"""Integration setup for integration_blueprint."""

from typing import TYPE_CHECKING

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.loader import async_get_loaded_integration

from .api import IntegrationBlueprintApiClient
from .coordinator import IntegrationBlueprintDataUpdateCoordinator
from .data import IntegrationBlueprintData

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import IntegrationBlueprintConfigEntry

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
]


# NOTE: this template does not implement `async_migrate_entry`. Add it here when
# you bump `ConfigFlow.VERSION` in config_flow.py and need to migrate existing
# entries to the new schema.
# https://developers.home-assistant.io/docs/config_entries_index/#migrating-to-a-new-version


# https://developers.home-assistant.io/docs/config_entries_index/#setting-up-an-entry
async def async_setup_entry(
    hass: HomeAssistant,
    entry: IntegrationBlueprintConfigEntry,
) -> bool:
    """Set up this integration using UI."""
    client = IntegrationBlueprintApiClient(
        username=entry.data[CONF_USERNAME],
        password=entry.data[CONF_PASSWORD],
        session=async_get_clientsession(hass),
    )
    coordinator = IntegrationBlueprintDataUpdateCoordinator(
        hass=hass,
        config_entry=entry,
        client=client,
    )
    entry.runtime_data = IntegrationBlueprintData(
        client=client,
        integration=async_get_loaded_integration(hass, entry.domain),
        coordinator=coordinator,
    )

    # https://developers.home-assistant.io/docs/integration_fetching_data#coordinated-single-api-poll-for-data-for-all-entities
    await coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


# NOTE: this template does not register an `entry.add_update_listener`.
# If you add an options flow in config_flow.py, subclass `OptionsFlowWithReload`
# so Home Assistant reloads the config entry automatically on option changes.
# Do not combine `entry.add_update_listener` with `OptionsFlowWithReload` or
# config-flow reloading helpers (deprecated in HA Core 2026.6+).
# https://developers.home-assistant.io/blog/2026/05/07/config-entry-listener-together-with-reloading-methods/
async def async_unload_entry(
    hass: HomeAssistant,
    entry: IntegrationBlueprintConfigEntry,
) -> bool:
    """Handle removal of an entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
