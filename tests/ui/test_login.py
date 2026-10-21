from playwright.sync_api import expect
from pages.login_page import LoginPage


def test_login(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    expect(page).to_have_url("http://localhost:5173/dashboard")
    expect(page.get_by_role("button", name="Logout")).to_be_enabled()

def test_login_wrong_password(page):
    url = "http://localhost:5173/login"
    page.goto(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "WrongPassword123!")


    expect(page.get_by_text("Invalid email or password")).to_be_visible()
    expect(page).to_have_url(url)

def test_login_empty(page):
    url = "http://localhost:5173/login"
    page.goto(url)

    login_page = LoginPage(page)
    login_page.login("", "")

    expect(page.get_by_text("Email is required.")).to_be_visible()
    expect(page).to_have_url(url)

def test_logout(page):
    url = "http://localhost:5173/login"
    page.goto(url)


    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    expect(page).to_have_url("http://localhost:5173/dashboard")
    expect(page.get_by_role("button", name="Logout")).to_be_enabled()

    login_page.logout()
    expect(page).to_have_url(url)
    expect(page.get_by_role("button", name="Logout")).not_to_be_visible()

def test_login_reload(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    expect(page).to_have_url("http://localhost:5173/dashboard")
    expect(page.get_by_role("button", name="Logout")).to_be_enabled()

    page.reload()

    expect(page).to_have_url("http://localhost:5173/dashboard")
    expect(page.get_by_role("button", name="Logout")).to_be_enabled()