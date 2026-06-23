import pytest
from auth import get_token

@pytest.fixture
def teacher01_token():
    token = get_token("teacher01", "123456")
    return token

@pytest.fixture
def teacher02_token():
    token = get_token("teacher02", "654321")
    return token

@pytest.fixture
def student01_token():
    token = get_token("student01", "123456")
    return token