
class ProjectsPage:

    def __init__(self, page):
        self.page = page

        self.projects = page.get_by_role("link", name="Projects")
        self.create_project_button = page.get_by_role("button", name="Create Project")
        self.delete_button = page.get_by_role("button", name="Delete")


        self.name = page.get_by_role("textbox", name="Name *")
        self.key = page.get_by_role("textbox", name="Key *")
        self.create_button = page.get_by_role("button", name="Create")

        self.back_to_projects_button = page.get_by_role("button", name="Back to Projects")
        self.edit_button = page.get_by_role("button", name="Edit")
        self.save_changes_button = page.get_by_role("button", name="Save Changes")

    def go_to_projects(self):
        self.projects.click()

    def go_to_create_project(self):
        self.create_project_button.click()

    def create_project(self, name, key):
        self.name.fill(name)
        self.key.fill(key)
        self.create_button.click()

    def back_to_projects(self):
        self.back_to_projects_button.click()

    def go_to_edit_project(self):
        self.edit_button.click()

    def update_project_name(self, new_name):
        self.name.fill(new_name)
        self.save_changes_button.click()

    def delete_project(self):
        self.delete_button.click()

    def delete_project_from_projects(self, id):
        self.delete_button.click()

