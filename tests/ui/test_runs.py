from playwright.sync_api import expect
from pages.runs_page import RunsPage
import uuid

def test_open_runs(authorized_page, app_url):
    runs_page = RunsPage(authorized_page)
    runs_page.go_to_runs()

    expect(authorized_page).to_have_url("http://localhost:5173/test-runs")
    expect(authorized_page.get_by_role("heading", name="Test Runs")).to_be_visible()
    expect(authorized_page.locator(".table-wrapper")).to_be_visible()

def test_create_test_run_valid(authorized_page, app_url):
    runs_page = RunsPage(authorized_page)
    runs_page.go_to_runs()
    run_name = f"R_{uuid.uuid4().hex[:6].upper()}"


    runs_page.go_to_create_run()
    expect(authorized_page).to_have_url("http://localhost:5173/test-runs/new")
    expect(authorized_page.get_by_role("heading", name="Create Test Run")).to_be_visible()

    runs_page.create_run(run_name)
    expect(authorized_page.get_by_role("heading", name=run_name)).to_be_visible()
    runs_page.back_to_runs()
    expect(authorized_page).to_have_url("http://localhost:5173/test-runs")
