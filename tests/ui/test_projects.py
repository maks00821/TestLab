from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.projects_page import ProjectsPage
import uuid


def test_open_projects(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")
    expect(page).to_have_url("http://localhost:5173/dashboard")

    projects_page = ProjectsPage(page)
    projects_page.go_to_projects()

    expect(page).to_have_url("http://localhost:5173/projects")
    expect(page.get_by_role("heading", name="Projects")).to_be_visible()
    expect(page.locator(".table-wrapper")).to_be_visible()

def test_create_project(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)
    project_key = f"T_{uuid.uuid4().hex[:6].upper()}"
    project_name = f"UI Test Project {project_key}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")
    expect(page).to_have_url("http://localhost:5173/dashboard")

    projects_page = ProjectsPage(page)
    projects_page.go_to_projects()
    expect(page).to_have_url("http://localhost:5173/projects")

    projects_page.go_to_create_project()
    expect(page).to_have_url("http://localhost:5173/projects/new")
    expect(page.get_by_role("heading", name="Create Project")).to_be_visible()

    projects_page.create_project(project_name, project_key)

    expect(page.get_by_role("heading", name=project_name)).to_be_visible()
    projects_page.back_to_projects()
    expect(page.locator(".table-wrapper")).to_contain_text(project_name)

def test_create_project_duplicate_key(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)
    project_key = f"T_{uuid.uuid4().hex[:6].upper()}"
    project_name = f"UI Test Project {project_key}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")
    expect(page).to_have_url("http://localhost:5173/dashboard")

    projects_page = ProjectsPage(page)
    projects_page.go_to_projects()
    expect(page).to_have_url("http://localhost:5173/projects")

    projects_page.go_to_create_project()
    expect(page).to_have_url("http://localhost:5173/projects/new")
    expect(page.get_by_role("heading", name="Create Project")).to_be_visible()

    projects_page.create_project(project_name, project_key)

    expect(page.get_by_role("heading", name=project_name)).to_be_visible()
    projects_page.back_to_projects()
    expect(page.locator(".table-wrapper")).to_contain_text(project_name)

    projects_page.go_to_create_project()
    projects_page.create_project(project_name, project_key)
    expect(page.get_by_text("An error occurred.")).to_be_visible()
    expect(page).to_have_url("http://localhost:5173/projects/new")
    projects_page.go_to_projects()
    expect(page.get_by_text(project_key, exact=True)).to_have_count(1)


def test_edit_project(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)

    project_key = f"T_{uuid.uuid4().hex[:6].upper()}"
    project_name = f"UI Test Project {project_key}"
    updated_name = project_key + "Updated"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")
    expect(page).to_have_url("http://localhost:5173/dashboard")

    projects_page = ProjectsPage(page)
    projects_page.go_to_projects()
    expect(page).to_have_url("http://localhost:5173/projects")

    projects_page.go_to_create_project()
    expect(page).to_have_url("http://localhost:5173/projects/new")
    expect(page.get_by_role("heading", name="Create Project")).to_be_visible()

    projects_page.create_project(project_name, project_key)
    expect(page.get_by_role("heading", name=project_name)).to_be_visible()

    projects_page.go_to_edit_project()
    projects_page.update_project_name(updated_name)

    expect(page.get_by_role("heading", name=updated_name)).to_be_visible()

    projects_page.go_to_projects()
    expect(page.locator(".table-wrapper")).to_contain_text(updated_name)


def test_delete_project(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)
    project_key = f"T_{uuid.uuid4().hex[:6].upper()}"
    project_name = f"UI Test Project {project_key}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")
    expect(page).to_have_url("http://localhost:5173/dashboard")

    projects_page = ProjectsPage(page)
    projects_page.go_to_projects()
    expect(page).to_have_url("http://localhost:5173/projects")

    projects_page.go_to_create_project()
    expect(page).to_have_url("http://localhost:5173/projects/new")
    expect(page.get_by_role("heading", name="Create Project")).to_be_visible()

    projects_page.create_project(project_name, project_key)
    expect(page.get_by_role("heading", name=project_name)).to_be_visible()

    page.on("dialog", lambda dialog: dialog.accept())
    projects_page.delete_project()



    expect(page).to_have_url("http://localhost:5173/projects")
    expect(page.locator(".table-wrapper")).not_to_contain_text(project_key)


def test_delete_project_from_projects(page):
    url = "http://localhost:5173/login"
    page.goto(url)
    expect(page).to_have_url(url)
    project_key = f"T_{uuid.uuid4().hex[:6].upper()}"
    project_name = f"UI Test Project {project_key}"

    login_page = LoginPage(page)
    login_page.login("admin@testlab.com", "Admin123!")
    expect(page).to_have_url("http://localhost:5173/dashboard")

    projects_page = ProjectsPage(page)
    projects_page.go_to_projects()
    expect(page).to_have_url("http://localhost:5173/projects")

    projects_page.go_to_create_project()
    expect(page).to_have_url("http://localhost:5173/projects/new")
    expect(page.get_by_role("heading", name="Create Project")).to_be_visible()

    projects_page.create_project(project_name, project_key)
    expect(page.get_by_role("heading", name=project_name)).to_be_visible()

    projects_page.back_to_projects()
    expect(page).to_have_url("http://localhost:5173/projects")


    project_row = page.locator("tr").filter(has_text=project_key)

    def handle_dialog(dialog):
        assert dialog.type == "confirm"
        assert dialog.message == (
            f'Are you sure you want to delete project "{project_name}"?'
        )
        dialog.accept()

    page.once("dialog", handle_dialog)
    project_row.get_by_role("button", name="Delete").click()

    expect(page.locator(".table-wrapper")).not_to_contain_text(project_key)





