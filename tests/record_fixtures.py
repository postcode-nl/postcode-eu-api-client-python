"""Record real Postcode.eu API responses as test fixtures.

Every run makes about 15 real API calls: only rerun when the fixtures need refreshing. Usage:

    POSTCODE_EU_API_KEY=... POSTCODE_EU_API_SECRET=... uv run python tests/record_fixtures.py

Only response bodies (and the status for errors) are saved, no request headers or credentials. Account info and
reseller responses are not recorded: they describe the account itself.
"""

import json
import os
import secrets
import sys
from pathlib import Path
from typing import Any

import requests

from postcode_eu_api_client import Client

FIXTURES_DIR = Path(__file__).parent / 'fixtures'


def save(name: str, data: Any) -> None:
    path = FIXTURES_DIR / f'{name}.json'
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Saved {path.name}')


def save_error(name: str, response: requests.Response) -> None:
    save(name, {'status': response.status_code, 'body': response.text})


def main() -> None:
    try:
        key, secret = os.environ['POSTCODE_EU_API_KEY'], os.environ['POSTCODE_EU_API_SECRET']
    except KeyError:
        sys.exit('Set POSTCODE_EU_API_KEY and POSTCODE_EU_API_SECRET.')

    client = Client(key, secret, 'postcode-eu-api-client/record-fixtures')
    api_url = os.environ.get('POSTCODE_EU_API_URL')
    if api_url:
        client._SERVER_URL = api_url.rstrip('/') + '/'
    FIXTURES_DIR.mkdir(exist_ok=True)

    # International autocomplete: a street, then the address it leads to, then its details.
    session = secrets.token_hex(16)
    streets = client.international_autocomplete('nld', 'julianastraat 30 haarlem', session)
    save('autocomplete-nld-julianastraat-30-haarlem', streets)
    match = streets['matches'][0]
    if match['precision'] != 'Address':
        match = client.international_autocomplete(match['context'], match['value'], session)['matches'][0]
    save('address-details-nld-julianastraat-30-haarlem', client.international_get_details(match['context'], session))
    save('supported-countries', client.international_get_supported_countries())

    # Dutch addresses.
    save('nl-2012ES-30', client.dutch_address_by_postcode('2012ES', 30))
    save('nl-2161AM-166b', client.dutch_address_by_postcode('2161AM', 166, 'b'))
    save('nl-rd-103242-487716', client.dutch_address_rd(103242, 487716))
    save('nl-latlon-52.37487801-4.62714526', client.dutch_address_lat_lon(52.37487801, 4.62714526))
    save('nl-bag-number-designation-0392200000029398', client.dutch_address_bag_number_designation('0392200000029398'))
    save('nl-bag-addressable-object-0392010000029398', client.dutch_address_bag_addressable_object('0392010000029398'))
    save('nl-postcode-ranges-2012ES', client.dutch_address_postcode_ranges('2012ES'))

    # International validation and country information.
    save('validate-bel-leystraat-11', client.validate('BEL', '2000', 'antwerpen', 'leystraat', '11'))
    save('country-nld', client.get_country('nld'))

    # Error responses, recorded without the client so the raw response is kept.
    session_auth = (key, secret)
    save_error('error-not-found', requests.get(
        client._SERVER_URL + 'nl/v1/addresses/postcode/1064DG/99', auth=session_auth, timeout=10
    ))
    save_error('error-invalid-credentials', requests.get(
        client._SERVER_URL + 'nl/v1/addresses/postcode/2012ES/30', auth=('invalid', 'invalid'), timeout=10
    ))


if __name__ == '__main__':
    main()
