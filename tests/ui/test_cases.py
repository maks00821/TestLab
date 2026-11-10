from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.cases_page import PageTestCases
import uuid

def test_cases_page(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    expect(page).to_have_url("http://localhost:5173/test-cases")
    expect(page.get_by_role("heading", name="Test Cases")).to_be_visible()
    expect(page.locator(".table-wrapper")).to_be_visible()

def test_create_test_case(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    page_test_cases.create_test_case()
    expect(page.get_by_role("heading", name="TEST")).to_be_visible()

def test_delete_test_case(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    page_test_cases.create_test_case()

    page.on("dialog", lambda dialog: dialog.accept())
    page_test_cases.delete_test_case_button.click()

    expect(page).to_have_url("http://localhost:5173/test-cases")
    expect(page.get_by_role("heading", name="Test Cases")).to_be_visible()
    expect(page.locator(".table-wrapper")).to_be_visible()

def test_edit_test_case(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    page_test_cases.create_test_case()
    page_test_cases.edit_test_case_button.click()
    expect(page.get_by_role("heading", name="Edit Test Case"))
    page_test_cases.edit_test_case()
    expect(page.get_by_role("heading", name="123")).to_be_visible()

    page.on("dialog", lambda dialog: dialog.accept())
    page_test_cases.delete_test_case_button.click()


def test_search_test_case(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)
    test_case_name = f"UI Test Case Search {uuid.uuid4().hex[:6]}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    page_test_cases.create_test_case(test_case_name)
    page_test_cases.back_button.click()
    page_test_cases.search_field.fill(test_case_name)

    expect(page.locator("tr").filter(has_text=test_case_name)).to_be_visible()
    expect(page.locator("tr").filter(has_text=test_case_name)).to_have_count(1)

def test_create_test_case_empty_fields(page):
    page.goto("http://localhost:5173/login")

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()

    page_test_cases.create_test_case_button.click()
    page_test_cases.create_button.click()

    expect(page.get_by_text("Title is required and cannot")).to_be_visible()
    expect(page.get_by_text("Project is required.")).to_be_visible()
    expect(page.get_by_text("Expected result is required")).to_be_visible()

def test_filter_test_cases_by_project(page):
    url = "http://localhost:5173/login"
    page.goto(url)

    test_case_name = f"UI Case filter {uuid.uuid4().hex[:6]}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    page_test_cases.create_test_case(test_case_name)
    page_test_cases.back_button.click()
    expect(page.locator("tr").filter(has_text=test_case_name)).to_be_visible()
    page_test_cases.projects.select_option('TEST')

    expect(page.locator("tr").filter(has_text=test_case_name)).to_contain_text("TEST")

    expect(page.locator("tr").filter(has_text="UNTEST")).to_have_count(0)

def test_filter_test_cases_by_status(page):
    url = "http://localhost:5173/login"
    page.goto(url)

    test_case_name = f"UI Case filter by status {uuid.uuid4().hex[:6]}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    page_test_cases.create_test_case(test_case_name)
    page_test_cases.back_button.click()
    expect(page.locator("tr").filter(has_text=test_case_name)).to_be_visible()
    page_test_cases.status.select_option("ACTIVE")


    expect(page.locator("tr").filter(has_text=test_case_name)).to_contain_text("ACTIVE")
    expect(page.locator("tr").filter(has_text="DRAFT")).to_have_count(0)


def test_filter_test_cases_by_priority(page):
    url = "http://localhost:5173/login"
    page.goto(url)

    test_case_name = f"UI Case filter by status {uuid.uuid4().hex[:6]}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")

    page_test_cases = PageTestCases(page)
    page_test_cases.go_to_test_cases()
    page_test_cases.create_test_case(test_case_name)
    page_test_cases.back_button.click()
    expect(page.locator("tr").filter(has_text=test_case_name)).to_be_visible()
    page_test_cases.priority.select_option("CRITICAL")

    expect(page.locator("tr").filter(has_text=test_case_name)).to_contain_text("CRITICAL")
    expect(page.locator("tr").filter(has_text="HIGH")).to_have_count(0)
#def test_pagination