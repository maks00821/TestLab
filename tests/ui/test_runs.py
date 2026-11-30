from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.runs_page import RunsPage
import uuid

def test_open_runs(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")
    expect(page).to_have_url("http://localhost:5173/dashboard")

    runs_page = RunsPage(page)
    runs_page.go_to_runs()

    expect(page).to_have_url("http://localhost:5173/test-runs")
    expect(page.get_by_role("heading", name="Test Runs")).to_be_visible()
    expect(page.locator(".table-wrapper")).to_be_visible()

def test_create_test_run_valid(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)
    run_name = f"R_{uuid.uuid4().hex[:6].upper()}"


    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    runs_page = RunsPage(page)
    runs_page.go_to_runs()

    runs_page.go_to_create_run()
    expect(page).to_have_url("http://localhost:5173/test-runs/new")
    expect(page.get_by_role("heading", name="Create Test Run")).to_be_visible()

    runs_page.create_run(run_name)
    expect(page.get_by_role("heading", name=run_name)).to_be_visible()
    runs_page.back_to_runs()
    expect(page).to_have_url("http://localhost:5173/test-runs")
