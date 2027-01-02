from playwright.sync_api import expect
import uuid

def test_open_runs(runs_page, app_url):

    runs_page.go_to_runs()

    expect(runs_page.page).to_have_url(f"{app_url}/test-runs")
    expect(runs_page.page.get_by_role("heading", name="Test Runs")).to_be_visible()
    expect(runs_page.page.locator(".table-wrapper")).to_be_visible()

def test_create_test_run_valid(runs_page, app_url):

    runs_page.go_to_runs()
    run_name = f"R_{uuid.uuid4().hex[:6].upper()}"


    runs_page.go_to_create_run()
    expect(runs_page.page).to_have_url(f"{app_url}/test-runs/new")
    expect(runs_page.page.get_by_role("heading", name="Create Test Run")).to_be_visible()

    runs_page.create_run(run_name)
    expect(runs_page.page.get_by_role("heading", name=run_name)).to_be_visible()
    runs_page.back_to_runs()
    expect(runs_page.page).to_have_url(f"{app_url}/test-runs")
