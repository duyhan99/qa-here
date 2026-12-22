import pytest

from api.shop_client import ShopClient
from case_file import coverage, is_undecided, load_cases
from demo_app.server import BUGS, DemoServer
from pages.login_page import LoginPage

PASSWORD = "Test@123456"


def pytest_addoption(parser):
    parser.addini("case_file", "test case CSV from module 01", type="paths")
    parser.addoption("--case-report", action="store_true", help="show which test cases are automated")
    parser.addoption("--demo-bug", choices=BUGS, help="break the demo app to see tests fail")


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Stop early if a test points to a case that does not exist or has no expected result."""
    linked = {i for item in items for mark in item.iter_markers("case") for i in mark.args}
    paths = config.getini("case_file")
    if not paths:
        return
    cases = load_cases(paths[0])
    for case_id in sorted(linked):
        if case_id not in cases:
            raise pytest.UsageError(f"{case_id} is not in the case file")
        if is_undecided(cases[case_id]):
            raise pytest.UsageError(f"{case_id} has no expected result yet: {cases[case_id]['expected_result']}")
    config.case_groups = coverage(cases, linked)


def pytest_terminal_summary(terminalreporter, config):
    if config.getoption("--case-report"):
        terminalreporter.section("test cases")
        for name, ids in getattr(config, "case_groups", {}).items():
            terminalreporter.write_line(f"{name}: {len(ids)}  {' '.join(ids)}")


@pytest.fixture(scope="session")
def demo_server(request):
    """The demo app, or None when --base-url points to another site."""
    if request.config.getoption("base_url"):
        yield None
        return
    with DemoServer(request.config.getoption("--demo-bug")) as server:
        yield server


@pytest.fixture(scope="session")
def base_url(request, demo_server):
    return demo_server.url if demo_server else request.config.getoption("base_url")


@pytest.fixture
def demo(demo_server):
    """Clean demo data for one test. Tests that use it are skipped on other sites."""
    if demo_server is None:
        pytest.skip("needs the demo app")
    demo_server.shop.reset()
    return demo_server.shop


@pytest.fixture
def login_page(page):
    login = LoginPage(page)
    login.open()
    return login


@pytest.fixture
def client_for(demo, base_url):
    """Return a function that creates a customer and gives back a logged-in API client."""
    def create(email):
        demo.add_user(email, PASSWORD)
        response = ShopClient(base_url).login(email, PASSWORD)
        assert response.status_code == 200, response.text
        return ShopClient(base_url, response.json()["token"])
    return create
