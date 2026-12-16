import re

import pytest
import responses
from api_responses import ADDRESS_CONTEXT, API_URL, SESSION, fixture, requested_url

from postcode_eu_api_client import Client, InvalidSessionValueException

AUTOCOMPLETE_URL = API_URL + 'international/v1/autocomplete/'


def test_autocomplete_returns_matches(client: Client, api: responses.RequestsMock):
    matches = fixture('autocomplete-nld-julianastraat-30-haarlem')
    api.get(AUTOCOMPLETE_URL + 'nld/julianastraat%2030%20haarlem', json=matches)

    result = client.international_autocomplete('nld', 'julianastraat 30 haarlem', SESSION)

    assert result == matches


def test_autocomplete_sends_session_header(client: Client, api: responses.RequestsMock):
    api.get(re.compile(AUTOCOMPLETE_URL + '.*'), json=fixture('autocomplete-nld-julianastraat-30-haarlem'))

    client.international_autocomplete('nld', 'julianastraat', SESSION)

    assert api.calls[0].request.headers['X-Autocomplete-Session'] == SESSION


@pytest.mark.parametrize(
    ('language', 'building_list_mode', 'path'),
    [
        (None, None, 'nld/a%2Fb%3Fc'),
        ('nl-NL', None, 'nld/a%2Fb%3Fc/nl-NL'),
        ('nl-NL', 'paged', 'nld/a%2Fb%3Fc/nl-NL/paged'),
        (None, 'paged', 'nld/a%2Fb%3Fc//paged'),
    ],
)
def test_autocomplete_path_has_escaped_term_and_optional_language_and_building_list_mode(
    client: Client, api: responses.RequestsMock, language: str | None, building_list_mode: str | None, path: str
):
    api.get(re.compile(AUTOCOMPLETE_URL + '.*'), json={'newContext': None, 'matches': []})

    client.international_autocomplete('nld', 'a/b?c', SESSION, language, building_list_mode)

    assert requested_url(api) == AUTOCOMPLETE_URL + path


@pytest.mark.parametrize('session', ['', 'short', 'x' * 65, 'has space in it', 'semicolon;session'])
def test_invalid_session_is_rejected_without_request(client: Client, api: responses.RequestsMock, session: str):
    with pytest.raises(InvalidSessionValueException):
        client.international_autocomplete('nld', 'julianastraat', session)
    with pytest.raises(InvalidSessionValueException):
        client.international_get_details(ADDRESS_CONTEXT, session)

    assert len(api.calls) == 0


@pytest.mark.parametrize('session', ['abcd-EF_.', 'A' * 64])
def test_session_with_allowed_characters_and_length_is_accepted(
    client: Client, api: responses.RequestsMock, session: str
):
    api.get(re.compile(AUTOCOMPLETE_URL + '.*'), json={'newContext': None, 'matches': []})

    client.international_autocomplete('nld', 'julianastraat', session)

    assert len(api.calls) == 1


def test_address_details_are_returned_for_context(client: Client, api: responses.RequestsMock):
    details = fixture('address-details-nld-julianastraat-30-haarlem')
    api.get(API_URL + 'international/v1/address/' + ADDRESS_CONTEXT, json=details)

    result = client.international_get_details(ADDRESS_CONTEXT, SESSION)

    assert result == details
    assert api.calls[0].request.headers['X-Autocomplete-Session'] == SESSION


def test_address_details_context_is_escaped(client: Client, api: responses.RequestsMock):
    api.get(re.compile(API_URL + '.*'), json={})

    client.international_get_details('nld/../x', SESSION)

    assert requested_url(api) == API_URL + 'international/v1/address/nld%2F..%2Fx'


def test_supported_countries_are_returned(client: Client, api: responses.RequestsMock):
    countries = fixture('supported-countries')
    api.get(API_URL + 'international/v1/supported-countries', json=countries)

    assert client.international_get_supported_countries() == countries
