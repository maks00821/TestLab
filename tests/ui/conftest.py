import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage
from pages.runs_page import RunsPage


@pytest.fixture
def username():
    return "admin@testlab.com"


@pytest.fixture(scope="session")
def app_url():
    return "http://localhost:5173"


@pytest.fixture
def authorized_page(page: Page, app_url, username):
    page.goto(f"{app_url}/login")

    login_page = LoginPage(page)
    login_page.login(username, "Admin123!")

    expect(page).to_have_url(f"{app_url}/dashboard")

    return page

@pytest.fixture
def runs_page(authorized_page):
    return RunsPage(authorized_page)