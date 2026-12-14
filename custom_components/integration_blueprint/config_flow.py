"""Adds config flow for integration_blueprint."""

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.loader import async_get_loaded_integration
from homeassistant.util import slugify

from .api import (
    IntegrationBlueprintApiClient,
    IntegrationBlueprintApiClientAuthenticationError,
    IntegrationBlueprintApiClientCommunicationError,
    IntegrationBlueprintApiClientError,
)
from .const import DOMAIN, LOGGER

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_USERNAME): selector.TextSelector(
            selector.TextSelectorConfig(
                type=selector.TextSelectorType.TEXT,
            ),
        ),
        vol.Required(CONF_PASSWORD): selector.TextSelector(
            selector.TextSelectorConfig(
                type=selector.TextSelectorType.PASSWORD,
            ),
        ),
    },
)


# NOTE: this template only implements the initial `user` step. Production
# integrations typically also implement:
#   - reauth flow (triggered by raising ConfigEntryAuthFailed from the
#     coordinator) — async_step_reauth + async_step_reauth_confirm
#   - reconfigure flow — async_step_reconfigure
#   - options flow — subclass `config_entries.OptionsFlowWithReload` for
#     runtime-tunable settings (poll interval, etc.); Home Assistant reloads
#     the entry automatically when options change, so do not combine it with
#     `entry.add_update_listener` (deprecated in HA Core 2026.6+)
#   - discovery — declare zeroconf/ssdp/dhcp/bluetooth/usb/mqtt matchers in
#     manifest.json and implement the corresponding async_step_<source>
# NOTE (SSOT): keep connection identity and credentials in `entry.data`
# (updated via reauth/reconfigure) and runtime-tunable settings in
# `entry.options` — never duplicate the same key in both.
# https://developers.home-assistant.io/docs/config_entries_config_flow_handler
class IntegrationBlueprintFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for integration_blueprint."""

    VERSION = 1

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle a flow initialized by the user."""
        _errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await self._test_credentials(
                    username=user_input[CONF_USERNAME],
                    password=user_input[CONF_PASSWORD],
                )
            except IntegrationBlueprintApiClientAuthenticationError as exception:
                LOGGER.warning(exception)
                _errors["base"] = "auth"
            except IntegrationBlueprintApiClientCommunicationError as exception:
                LOGGER.error(exception)
                _errors["base"] = "connection"
            except IntegrationBlueprintApiClientError as exception:
                LOGGER.exception(exception)
                _errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(
                    ## Do NOT use this in production code
                    ## The unique_id should never be something that can change
                    ## https://developers.home-assistant.io/docs/config_entries_config_flow_handler#unique-ids
                    unique_id=slugify(user_input[CONF_USERNAME])
                )
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=user_input[CONF_USERNAME],
                    data=user_input,
                )

        integration = async_get_loaded_integration(self.hass, DOMAIN)
        suggested_values = (
            {k: v for k, v in user_input.items() if k != CONF_PASSWORD}
            if user_input is not None
            else None
        )

        return self.async_show_form(
            step_id="user",
            description_placeholders={
                "documentation_url": integration.documentation or "",
            },
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA,
                suggested_values,
            ),
            errors=_errors,
        )

    async def _test_credentials(self, username: str, password: str) -> None:
        """Validate credentials."""
        client = IntegrationBlueprintApiClient(
            username=username,
            password=password,
            session=async_get_clientsession(self.hass),
        )
        await client.async_get_data()
