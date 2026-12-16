"""How the client talks to the API: authentication, identification, responses and errors."""

import base64
import importlib.metadata
import platform

import pytest
import requests
import responses
from api_responses import API_URL, fixture

import postcode_eu_api_client
from postcode_eu_api_client import (
    AuthenticationException,
    BadRequestException,
    Client,
    CurlException,
    ForbiddenException,
    InvalidJsonResponseException,
    NotFoundException,
    PostcodeEuException,
    ServerUnavailableException,
    TooManyRequestsException,
    UnexpectedException,
)

COUNTRIES_URL = API_URL + 'international/v1/supported-countries'
PACKAGE_VERSION = importlib.metadata.version('postcode-eu-api-client')


def test_requests_are_authenticated_with_key_and_secret(client: Client, api: responses.RequestsMock):
    api.get(COUNTRIES_URL, json=[])

    client.international_get_supported_countries()

    credentials = base64.b64encode(b'key:secret').decode()
    assert api.calls[0].request.headers['Authorization'] == f'Basic {credentials}'


def test_user_agent_identifies_platform_client_and_python(client: Client, api: responses.RequestsMock):
    api.get(COUNTRIES_URL, json=[])

    client.international_get_supported_countries()

    assert api.calls[0].request.headers['User-Agent'] == (
        f'TestShop/1.0 postcode_eu_api_client.client/{PACKAGE_VERSION} Python/{platform.python_version()}'
    )


def test_user_agent_is_limited_to_1024_characters(api: responses.RequestsMock):
    api.get(COUNTRIES_URL, json=[])

    Client('key', 'secret', 'x' * 2000).international_get_supported_countries()

    assert api.calls[0].request.headers['User-Agent'] == 'x' * 1024


def test_package_version_is_exposed():
    assert postcode_eu_api_client.__version__ == PACKAGE_VERSION


def test_response_headers_of_latest_call_are_available_by_lowercase_name(client: Client, api: responses.RequestsMock):
    api.get(COUNTRIES_URL, json=[], headers={'X-Request-Id': 'first'})
    api.get(API_URL + 'international/v1/country/nld', json=fixture('country-nld'), headers={'X-Cache': 'HIT'})

    client.international_get_supported_countries()
    client.get_country('nld')

    headers = client.get_api_call_response_headers()
    assert headers['x-cache'] == ['HIT']
    assert 'x-request-id' not in headers


def test_invalid_credentials_raise_authentication_exception(client: Client, api: responses.RequestsMock):
    error = fixture('error-invalid-credentials')
    api.get(COUNTRIES_URL, status=error['status'], body=error['body'], content_type='application/json')

    with pytest.raises(AuthenticationException, match='API credentials'):
        client.international_get_supported_countries()


def test_unknown_address_raises_not_found_exception(client: Client, api: responses.RequestsMock):
    error = fixture('error-not-found')
    api.get(
        API_URL + 'nl/v1/addresses/postcode/1064DG/99',
        status=error['status'],
        body=error['body'],
        content_type='application/json',
    )

    with pytest.raises(NotFoundException):
        client.dutch_address_by_postcode('1064DG', 99)


@pytest.mark.parametrize(
    ('status', 'exception', 'message'),
    [
        (400, BadRequestException, f'bad request for `{COUNTRIES_URL}`'),
        (429, TooManyRequestsException, 'slow down: Rate limit exceeded'),
        (503, ServerUnavailableException, 'not available: Rate limit exceeded'),
        (500, UnexpectedException, 'code `500`'),
        (302, UnexpectedException, 'code `302`'),
    ],
)
def test_error_status_raises_matching_exception(
    client: Client, api: responses.RequestsMock, status: int, exception: type[Exception], message: str
):
    api.get(COUNTRIES_URL, status=status, body='Rate limit exceeded')

    with pytest.raises(exception, match=message):
        client.international_get_supported_countries()


def test_forbidden_exception_contains_api_explanation(client: Client, api: responses.RequestsMock):
    api.get(COUNTRIES_URL, status=403, json={'exception': 'Country not enabled.'})

    with pytest.raises(ForbiddenException, match='`Country not enabled.`'):
        client.international_get_supported_countries()


def test_forbidden_without_json_explanation_raises_forbidden_exception(client: Client, api: responses.RequestsMock):
    api.get(COUNTRIES_URL, status=403, body='<html>Forbidden</html>')

    with pytest.raises(ForbiddenException, match='`Unknown error`'):
        client.international_get_supported_countries()


def test_invalid_json_raises_invalid_json_response_exception(client: Client, api: responses.RequestsMock):
    api.get(COUNTRIES_URL, body='<html>Maintenance</html>')

    with pytest.raises(InvalidJsonResponseException):
        client.international_get_supported_countries()


@pytest.mark.parametrize('error', [requests.ConnectionError('refused'), requests.Timeout('timed out')])
def test_connection_failure_raises_curl_exception(
    client: Client, api: responses.RequestsMock, error: requests.RequestException
):
    api.get(COUNTRIES_URL, body=error)

    with pytest.raises(CurlException, match='Connection error'):
        client.international_get_supported_countries()


def test_all_client_exceptions_can_be_caught_as_postcode_eu_exception(client: Client, api: responses.RequestsMock):
    api.get(COUNTRIES_URL, status=500)

    with pytest.raises(PostcodeEuException):
        client.international_get_supported_countries()
    with pytest.raises(PostcodeEuException):
        client.dutch_address_by_postcode('invalid', 1)
    with pytest.raises(PostcodeEuException):
        client.international_autocomplete('nld', 'julianastraat', 'bad')
