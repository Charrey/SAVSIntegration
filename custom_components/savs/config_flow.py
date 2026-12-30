"""Adds config flow for Blueprint."""

from __future__ import annotations

import re

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, CONF_TOKEN
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.loader import async_get_loaded_integration
from homeassistant.util import slugify

from .api import (
    SavsApiClient,
    SavsApiClientAuthenticationError,
    SavsApiClientCommunicationError,
    SavsApiClientError,
)
from .const import (
    ACCOUNT_TYPE_FIRESAFE,
    ACCOUNT_TYPE_SAVS,
    ACCOUNT_TYPE_WISUALARM,
    CONF_ACCOUNT_TYPE,
    DEFAULT_ACCOUNT_TYPE,
    DOMAIN,
    LOGGER,
)

_ACCOUNT_TYPE_SELECTOR = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            {"value": ACCOUNT_TYPE_SAVS, "label": "SAVS"},
            {"value": ACCOUNT_TYPE_WISUALARM, "label": "WisuAlarm"},
            {"value": ACCOUNT_TYPE_FIRESAFE, "label": "FireSAFE"},
        ],
        mode=selector.SelectSelectorMode.DROPDOWN,
    )
)


class SavsFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for Savs."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(
        _config_entry: config_entries.ConfigEntry,
    ) -> SavsOptionsFlowHandler:
        """Create the options flow handler."""
        return SavsOptionsFlowHandler()

    async def async_step_user(
        self,
        user_input: dict | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle a flow initialized by the user."""
        _errors = {}
        if user_input is not None:
            try:
                email = user_input[CONF_EMAIL].lower()

                # Validate email format
                if not self._is_valid_email(email):
                    _errors["base"] = "invalid_email"
                else:
                    access_token = await self._test_credentials(
                        email=email,
                        password=user_input[CONF_PASSWORD],
                        account_type=user_input[CONF_ACCOUNT_TYPE],
                    )

                    await self.async_set_unique_id(
                        unique_id=slugify(email, separator="-")
                    )
                    self._abort_if_unique_id_configured()

                    return self.async_create_entry(
                        title=email,
                        data={
                            **user_input,
                            CONF_EMAIL: email,
                            CONF_TOKEN: access_token,
                        },
                    )

            except SavsApiClientAuthenticationError as exception:
                LOGGER.warning(exception)
                _errors["base"] = "auth"
            except SavsApiClientCommunicationError as exception:
                LOGGER.error(exception)
                _errors["base"] = "connection"
            except SavsApiClientError as exception:
                LOGGER.exception(exception)
                _errors["base"] = "unknown"

        integration = async_get_loaded_integration(self.hass, DOMAIN)
        assert integration.documentation is not None, (  # noqa: S101
            "Integration documentation URL is not set in manifest.json"
        )

        return self.async_show_form(
            step_id="user",
            description_placeholders={
                "documentation_url": integration.documentation,
            },
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_ACCOUNT_TYPE,
                        default=DEFAULT_ACCOUNT_TYPE,
                    ): _ACCOUNT_TYPE_SELECTOR,
                    vol.Required(
                        CONF_EMAIL,
                        default=(user_input or {}).get(CONF_EMAIL, vol.UNDEFINED),
                    ): selector.TextSelector(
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
            ),
            errors=_errors,
        )

    def _is_valid_email(self, email: str) -> bool:
        """Validate email format using regex."""
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return re.match(pattern, email) is not None

    async def _test_credentials(
        self, email: str, password: str, account_type: str = DEFAULT_ACCOUNT_TYPE
    ) -> str:
        """Validate credentials and return the access token."""
        client = SavsApiClient(
            email=email,
            password=password,
            session=async_create_clientsession(self.hass),
            account_type=account_type,
        )
        return await client.test_credentials()


class SavsOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for Savs."""

    async def async_step_init(
        self,
        user_input: dict | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current_account_type = self.config_entry.options.get(
            CONF_ACCOUNT_TYPE,
            self.config_entry.data.get(CONF_ACCOUNT_TYPE, DEFAULT_ACCOUNT_TYPE),
        )

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_ACCOUNT_TYPE,
                        default=current_account_type,
                    ): _ACCOUNT_TYPE_SELECTOR,
                },
            ),
        )
