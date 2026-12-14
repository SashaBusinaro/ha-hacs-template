"""Test the integration_blueprint config flow."""

from typing import TYPE_CHECKING

import pytest
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.integration_blueprint.api import (
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from custom_components.integration_blueprint.const import DOMAIN

if TYPE_CHECKING:
    from unittest.mock import AsyncMock

    from homeassistant.core import HomeAssistant

MOCK_USER_INPUT = {
    CONF_USERNAME: "test-user",
    CONF_PASSWORD: "super-secret-password",
}


async def test_user_flow_success(
    hass: HomeAssistant,
    mock_api_client: AsyncMock,
    mock_setup_entry: AsyncMock,
) -> None:
    """Test a successful user config flow."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": config_entries.SOURCE_USER},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["errors"] == {}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        MOCK_USER_INPUT,
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == MOCK_USER_INPUT[CONF_USERNAME]
    assert result["data"] == MOCK_USER_INPUT
    assert result["result"].unique_id == "test_user"
    mock_api_client.assert_awaited_once()
    mock_setup_entry.assert_awaited_once()


@pytest.mark.parametrize(
    ("side_effect", "expected_error"),
    [
        (
            IntegrationBlueprintApiClientAuthenticationError("Invalid credentials"),
            "auth",
        ),
        (
            IntegrationBlueprintApiClientCommunicationError("Connection failed"),
            "connection",
        ),
        (
            IntegrationBlueprintApiClientError("Unexpected failure"),
            "unknown",
        ),
    ],
)
async def test_user_flow_errors_and_recovery(
    hass: HomeAssistant,
    mock_api_client: AsyncMock,
    mock_setup_entry: AsyncMock,
    side_effect: Exception,
    expected_error: str,
) -> None:
    """Test error handling, password exclusion from suggested values, and recovery."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": config_entries.SOURCE_USER},
    )

    mock_api_client.side_effect = side_effect
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        MOCK_USER_INPUT,
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": expected_error}

    # Verify username is preserved while password is never echoed back.
    schema_keys = {key.schema: key.description for key in result["data_schema"].schema}
    assert schema_keys[CONF_USERNAME] == {
        "suggested_value": MOCK_USER_INPUT[CONF_USERNAME],
    }
    assert schema_keys[CONF_PASSWORD] is None

    # Recover once the API succeeds.
    mock_api_client.side_effect = None
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        MOCK_USER_INPUT,
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    mock_setup_entry.assert_awaited_once()


async def test_user_flow_already_configured(
    hass: HomeAssistant,
    mock_api_client: AsyncMock,
) -> None:
    """Test aborting when the unique_id is already configured."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="test_user",
        data=MOCK_USER_INPUT,
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": config_entries.SOURCE_USER},
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        MOCK_USER_INPUT,
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    mock_api_client.assert_awaited_once()
