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


@pytest.fixture(scope="session")
def functional(wiring):
    from functional import Functional
    return Functional(download.FUNCTIONAL_FILE, wiring.all_names())


@pytest.fixture(scope="session")
def expression():
    from expression import Expression
    return Expression(download.EXPRESSION_FILE)
