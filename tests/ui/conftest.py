import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def app_url():
    return "http://localhost:5173"

@pytest.fixture
def authorized_page(page: Page, app_url):
    page.goto(f"{app_url}/login")

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    expect(page).to_have_url(f"{app_url}/dashboard")

    return page