from zoneinfo import reset_tzpath

import requests
from requests import HTTPError
from app.utils import get_custom_title
from unittest.mock import Mock
import pytest


def test_get_custom_title_success(mocker):
    response = Mock()
    response.content = b'<html><head><title>Test Title</title></head><body></body></html>'

    get_mock = mocker.patch(
        'requests.get',
        return_value=response
    )
    result = get_custom_title('http://example.com')
    assert result is not None
    assert result == 'Test Title'
    get_mock.assert_called()

def test_get_custom_title_exception(mocker ):
    mocker.patch(
        'requests.get',
        side_effect=HTTPError
    )
    result = get_custom_title('http://example.com')
    assert result is None

def test_get_custom_title_no_title(mocker):
    response = Mock()
    response.content = b'<html><head></head><body></body></html>'
    mocker.patch(
        'requests.get',
        return_value=response
    )

    result = get_custom_title('http://example.com')
    assert result is None
