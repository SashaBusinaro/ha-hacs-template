"""Test diagnostics for integration_blueprint."""

from typing import TYPE_CHECKING

from homeassistant.components.diagnostics import REDACTED
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from pytest_homeassistant.common import MockConfigEntry

from custom_components.integration_blueprint.const import DOMAIN
from custom_components.integration_blueprint.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import MOCK_API_DATA

if TYPE_CHECKING:
    from unittest.mock import AsyncMock

    from homeassistant.core import HomeAssistant


async def test_config_entry_diagnostics_redacts_credentials(
    hass: HomeAssistant,
    mock_api_client: AsyncMock,
) -> None:
    """Test that credentials are redacted while coordinator data is preserved."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_USERNAME: "secret-user",
            CONF_PASSWORD: "secret-password",
        },
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    mock_api_client.assert_awaited_once()

    diagnostics = await async_get_config_entry_diagnostics(hass, entry)

    assert diagnostics["entry_data"][CONF_USERNAME] == REDACTED
    assert diagnostics["entry_data"][CONF_PASSWORD] == REDACTED
    assert diagnostics["coordinator_data"] == MOCK_API_DATA
