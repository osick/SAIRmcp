import pytest

from sair_mcp.app import set_client
from sair_mcp.client import SairClient

BASE_URL = "https://sair.test/api/public/v1"


@pytest.fixture
def sair_client():
    c = SairClient(api_key="test_key", base_url=BASE_URL)
    set_client(c)
    yield c
    set_client(None)
    c.close()
