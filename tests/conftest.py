"""Shared test setup: load each dataset once for all tests."""

import pytest

import download


@pytest.fixture(scope="session", autouse=True)
def data_files():
    download.download_all()


@pytest.fixture(scope="session")
def wiring():
    from wiring import Wiring
    return Wiring(download.WIRING_FILE)
