"""Account calls. These responses describe the account itself, so they are made up instead of recorded."""

import json
from typing import Any

import pytest
import responses
from api_responses import API_URL

from postcode_eu_api_client import Client

CLIENT_ACCOUNT_URL = API_URL + 'reseller/v1/client'

CLIENT_ACCOUNT: dict[str, Any] = {
    'company_name': 'Example company',
    'country_iso': 'NLD',
    'vat_number': '',
    'contact_email': 'info@example.com',
    'subscription_amount': 100,
    'site_urls': ['example.com'],
    'invoice_email': 'billing@example.com',
    'invoice_reference': 'Ref 1',
    'invoice_address_line1': 'Julianastraat 30',
    'invoice_address_line2': '',
    'invoice_address_postal_code': '2012ES',
    'invoice_address_locality': 'Haarlem',
    'invoice_address_region': '',
    'invoice_address_country_iso': 'NLD',
}

CLIENT_ACCOUNT_POST_DATA = {
    'companyName': 'Example company',
    'countryIso': 'NLD',
    'vatNumber': '',
    'contactEmail': 'info@example.com',
    'subscriptionAmount': 100,
    'siteUrls': ['example.com'],
    'invoiceEmail': 'billing@example.com',
    'invoiceReference': 'Ref 1',
    'invoiceAddressLine1': 'Julianastraat 30',
    'invoiceAddressLine2': '',
    'invoiceAddressPostalCode': '2012ES',
    'invoiceAddressLocality': 'Haarlem',
    'invoiceAddressRegion': '',
    'invoiceAddressCountryIso': 'NLD',
}


def posted_data(api: responses.RequestsMock) -> Any:
    request = api.calls[0].request
    assert request.method == 'POST'
    assert request.headers['Content-Type'] == 'application/json'
    assert request.body is not None
    return json.loads(request.body)


def test_account_info_is_returned(client: Client, api: responses.RequestsMock):
    info = {
        'name': 'Example company',
        'hasAccess': True,
        'countries': ['NLD', 'BEL'],
        'adminEmail': 'admin@example.com',
        'contactEmail': 'info@example.com',
        'subscription': {'startDate': '2026-01-01T00:00:00+01:00', 'limit': 1000, 'usage': 12},
    }
    api.get(API_URL + 'account/v1/info', json=info)

    assert client.account_info() == info


def test_client_account_is_created_with_posted_details(client: Client, api: responses.RequestsMock):
    account = {'accountId': 1234, 'key': 'new-key', 'secret': 'new-secret'}
    api.post(CLIENT_ACCOUNT_URL, json=account)

    result = client.create_client_account(**CLIENT_ACCOUNT)

    assert result == account
    assert posted_data(api) == CLIENT_ACCOUNT_POST_DATA


def test_optional_client_account_details_are_posted_when_given(client: Client, api: responses.RequestsMock):
    api.post(CLIENT_ACCOUNT_URL, json={})

    client.create_client_account(**CLIENT_ACCOUNT, invoice_contact_name='Jan Jansen', is_test=True)

    assert posted_data(api) == CLIENT_ACCOUNT_POST_DATA | {'invoiceContactName': 'Jan Jansen', 'isTest': True}


@pytest.mark.parametrize(
    ('site_urls', 'expected'),
    [
        ('example.com', ['example.com']),
        (' example.com, shop.example.com ,, ', ['example.com', 'shop.example.com']),
        (['example.com', 'shop.example.com'], ['example.com', 'shop.example.com']),
    ],
)
def test_site_urls_are_posted_as_list(
    client: Client, api: responses.RequestsMock, site_urls: str | list[str], expected: list[str]
):
    api.post(CLIENT_ACCOUNT_URL, json={})

    account: dict[str, Any] = {**CLIENT_ACCOUNT, 'site_urls': site_urls}
    client.create_client_account(**account)

    assert posted_data(api)['siteUrls'] == expected
