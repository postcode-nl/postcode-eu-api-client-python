import re

import pytest
import responses
from api_responses import API_URL, fixture, requested_url

from postcode_eu_api_client import Client

VALIDATE_URL = API_URL + 'international/v1/validate/'


@pytest.fixture
def any_validate_url(api: responses.RequestsMock) -> None:
    api.get(re.compile(VALIDATE_URL + '.*'), json=fixture('validate-bel-leystraat-11'))


def test_validation_result_is_returned(client: Client, api: responses.RequestsMock):
    result = fixture('validate-bel-leystraat-11')
    api.get(VALIDATE_URL + 'bel?postcode=2000&locality=antwerpen&street=leystraat&building=11', json=result)

    assert client.validate('BEL', '2000', 'antwerpen', 'leystraat', '11') == result


@pytest.mark.usefixtures('any_validate_url')
def test_country_code_is_lowercased(client: Client, api: responses.RequestsMock):
    client.validate('NLD', postcode='2012ES')

    assert requested_url(api) == VALIDATE_URL + 'nld?postcode=2012ES'


@pytest.mark.usefixtures('any_validate_url')
def test_only_given_address_parts_are_sent_escaped(client: Client, api: responses.RequestsMock):
    client.validate('nld', locality="'s-Hertogenbosch", region='Noord-Brabant', street_and_building='Markt 1&2')

    assert requested_url(api) == (
        VALIDATE_URL + 'nld?locality=%27s-Hertogenbosch&region=Noord-Brabant&streetAndBuilding=Markt%201%262'
    )


@pytest.mark.usefixtures('any_validate_url')
def test_country_alone_is_sent_without_query(client: Client, api: responses.RequestsMock):
    client.validate('nld')

    assert requested_url(api) == VALIDATE_URL + 'nld'


def test_country_information_is_returned(client: Client, api: responses.RequestsMock):
    country = fixture('country-nld')
    api.get(API_URL + 'international/v1/country/nld', json=country)

    assert client.get_country('nld') == country
