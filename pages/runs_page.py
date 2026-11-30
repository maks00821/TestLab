class RunsPage:
    def __init__(self, page):
        self.page = page
        self.test_runs_button = page.get_by_role("link", name="Test Runs")
        self.create_run_button = page.get_by_role("button", name="Create Test Run")
        self.delete_button = page.get_by_role("button", name="Delete")

        self.project = page.get_by_role("combobox", name="Project *")
        self.name = page.get_by_role("textbox", name="Name *")
        self.description = page.get_by_role("textbox", name="Description")
        self.create_button = page.get_by_role("button", name="Create")
        self.back_to_runs_button = page.get_by_role("button", name="Back to Test Runs")


    def go_to_runs(self):
        self.test_runs_button.click()

    def go_to_create_run(self):
        self.create_run_button.click()

    def create_run(self, name):
        self.project.select_option(label="TEST (TEST)")
        self.name.fill(name)
        self.create_button.click()

    def back_to_runs(self):
        self.back_to_runs_button.click()