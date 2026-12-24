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


@pytest.fixture(scope="session")
def client(wiring, functional, expression):
    from app import create_app
    app = create_app(wiring, functional, expression)
    app.testing = True
    return app.test_client()
