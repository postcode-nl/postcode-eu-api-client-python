from collections.abc import Iterator

import pytest
import responses

from postcode_eu_api_client import Client


@pytest.fixture
def api() -> Iterator[responses.RequestsMock]:
    """The Postcode.eu API. Requests to unregistered URLs fail with a connection error."""
    with responses.RequestsMock(assert_all_requests_are_fired=False) as mock:
        yield mock


@pytest.fixture
def client() -> Client:
    return Client('key', 'secret', 'TestShop/1.0')
