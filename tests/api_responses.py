"""Postcode.eu API URLs and responses, recorded from the real API (see record_fixtures.py)."""

import json
from pathlib import Path
from typing import Any

import responses

API_URL = 'https://api.postcode.eu/'

# A context for autocomplete and address details calls, as returned by the API.
ADDRESS_CONTEXT = 'nld2FVB8THcXlc2ABbPI4OBX1bPRaO0XLgB0aEUmElwPCF143Q9LcOf8cdxttzuRlTFJ7NXFsyKhG6t9QejL4p3NAQtzJl6AyPf4rkX8Ko3OXqWWRBdDDRsNablQFQ7Om'
SESSION = '0123456789abcdef0123456789abcdef'

_FIXTURES_DIR = Path(__file__).parent / 'fixtures'


def fixture(name: str) -> Any:
    """A recorded API response body. Returns a fresh copy, so tests can modify it."""
    return json.loads((_FIXTURES_DIR / f'{name}.json').read_text(encoding='utf-8'))


def requested_url(api: responses.RequestsMock) -> str:
    """The URL of the only request made to the API."""
    assert len(api.calls) == 1
    url = api.calls[0].request.url
    assert url is not None
    return url
