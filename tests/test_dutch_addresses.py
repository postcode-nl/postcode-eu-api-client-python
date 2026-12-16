import re

import pytest
import responses
from api_responses import API_URL, fixture, requested_url

from postcode_eu_api_client import Client, InvalidPostcodeException

ADDRESSES_URL = API_URL + 'nl/v1/addresses/'


def test_address_is_returned_for_postcode_and_house_number(client: Client, api: responses.RequestsMock):
    address = fixture('nl-2012ES-30')
    api.get(ADDRESSES_URL + 'postcode/2012ES/30', json=address)

    assert client.dutch_address_by_postcode('2012ES', 30) == address


def test_house_number_addition_is_added_to_path(client: Client, api: responses.RequestsMock):
    address = fixture('nl-2161AM-166b')
    api.get(ADDRESSES_URL + 'postcode/2161AM/166/b', json=address)

    assert client.dutch_address_by_postcode('2161AM', 166, 'b') == address


@pytest.mark.parametrize(
    ('postcode', 'addition', 'path'),
    [
        (' 2012ES ', None, 'postcode/2012ES/30'),
        ('2012 ES', None, 'postcode/2012%20ES/30'),
        ('2012es', ' A ', 'postcode/2012es/30/A'),
        ('2012ES', 'B 12', 'postcode/2012ES/30/B%2012'),
        ('2012ES', 'a/b', 'postcode/2012ES/30/a%2Fb'),
    ],
)
def test_postcode_and_addition_are_trimmed_and_escaped(
    client: Client, api: responses.RequestsMock, postcode: str, addition: str | None, path: str
):
    api.get(re.compile(ADDRESSES_URL + '.*'), json=fixture('nl-2012ES-30'))

    client.dutch_address_by_postcode(postcode, 30, addition)

    assert requested_url(api) == ADDRESSES_URL + path


@pytest.mark.parametrize('postcode', ['', '0123AB', '123AB', '2012E', '2012ESX', '2012  ES', '2012-ES', 'ABCDEF'])
def test_invalid_postcode_is_rejected_without_request(client: Client, api: responses.RequestsMock, postcode: str):
    with pytest.raises(InvalidPostcodeException):
        client.dutch_address_by_postcode(postcode, 30)
    with pytest.raises(InvalidPostcodeException):
        client.dutch_address_postcode_ranges(postcode)

    assert len(api.calls) == 0


@pytest.mark.parametrize(('postcode', 'is_valid'), [('2012ES', True), ('2012 es', True), ('0123AB', False)])
def test_dutch_postcode_format_check(client: Client, postcode: str, is_valid: bool):
    assert client.is_valid_dutch_postcode_format(postcode) is is_valid


def test_closest_address_is_returned_for_rd_coordinates(client: Client, api: responses.RequestsMock):
    address = fixture('nl-rd-103242-487716')
    api.get(ADDRESSES_URL + 'rd/103242/487716', json=address)

    assert client.dutch_address_rd(103242, 487716) == address


def test_closest_address_is_returned_for_latitude_and_longitude(client: Client, api: responses.RequestsMock):
    address = fixture('nl-latlon-52.37487801-4.62714526')
    api.get(ADDRESSES_URL + 'latlon/52.37487801/4.62714526', json=address)

    assert client.dutch_address_lat_lon(52.37487801, 4.62714526) == address


def test_address_is_returned_for_bag_number_designation(client: Client, api: responses.RequestsMock):
    address = fixture('nl-bag-number-designation-0392200000029398')
    api.get(ADDRESSES_URL + 'bag/number-designation/0392200000029398', json=address)

    assert client.dutch_address_bag_number_designation('0392200000029398') == address


def test_addresses_are_returned_for_bag_addressable_object(client: Client, api: responses.RequestsMock):
    addresses = fixture('nl-bag-addressable-object-0392010000029398')
    api.get(ADDRESSES_URL + 'bag/addressable-object/0392010000029398', json=addresses)

    assert client.dutch_address_bag_addressable_object('0392010000029398') == addresses


def test_bag_ids_are_escaped(client: Client, api: responses.RequestsMock):
    api.get(re.compile(ADDRESSES_URL + '.*'), json={})

    client.dutch_address_bag_number_designation('1/2')

    assert requested_url(api) == ADDRESSES_URL + 'bag/number-designation/1%2F2'


def test_postcode_ranges_are_returned_for_trimmed_postcode(client: Client, api: responses.RequestsMock):
    ranges = fixture('nl-postcode-ranges-2012ES')
    api.get(API_URL + 'nl/v1/postcode-ranges/postcode/2012ES', json=ranges)

    assert client.dutch_address_postcode_ranges(' 2012ES ') == ranges
