"""Common fixtures for integration_blueprint tests."""

from typing import TYPE_CHECKING, Any
from unittest.mock import AsyncMock, patch

import pytest

if TYPE_CHECKING:
    from collections.abc import Generator

MOCK_API_DATA: dict[str, Any] = {
    "userId": 1,
    "id": 1,
    "title": "foo",
    "body": "sample body",
}


@pytest.fixture
def mock_setup_entry() -> Generator[AsyncMock]:
    """Override async_setup_entry."""
    with patch(
        "custom_components.integration_blueprint.async_setup_entry",
        return_value=True,
    ) as mock_setup:
        yield mock_setup


@pytest.fixture
def mock_api_client() -> Generator[AsyncMock]:
    """Mock IntegrationBlueprintApiClient.async_get_data."""
    with patch(
        "custom_components.integration_blueprint.api.IntegrationBlueprintApiClient.async_get_data",
        return_value=MOCK_API_DATA,
    ) as mock_get_data:
        yield mock_get_data
