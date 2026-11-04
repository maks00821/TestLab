class PageTestCases:

    def __init__(self, page):
        self.page = page

        self.test_cases_button = page.get_by_role("link", name="Test Cases")
        #локаторы для страницы проектов
        self.create_test_case_button = page.get_by_role("button", name="Create Test Case")
        self.previous_button = page.get_by_role("button", name="Previous")
        self.next_button = page.get_by_role("button", name="Next")
        self.search_field = page.get_by_role("searchbox", name="Search")
        self.projects = page.get_by_role("combobox", name="Projects")
        self.status = page.get_by_role("combobox", name="Status")
        self.priority = page.get_by_role("combobox", name="Priority")
        # локаторы для страницы создания проектов
        self.project_test_case = page.get_by_role("combobox", name="Project *")
        self.title_test_case = page.get_by_role("textbox", name="Title *")
        self.priority_test_case = page.get_by_role("combobox", name="Priority *")
        self.status_test_case = page.get_by_role("combobox", name="Status *")
        self.expected_result_test_case = page.get_by_role("textbox", name="Expected Result *")
        self.create_button = page.get_by_role("button", name="Create")
        # Локаторы которые могут быть везде
        self.edit_test_case_button = page.get_by_role("button", name="Edit")
        self.delete_test_case_button = page.get_by_role("button", name="Delete")
        self.back_button = page.get_by_role("button", name="Back to Test Cases")
        self.save_changes_button = page.get_by_role("button", name="Save Changes")


        self.logout_button = page.get_by_role("button", name="Logout")

    def go_to_test_cases(self):
        self.test_cases_button.click()


    def create_test_case(self, name="TEST"):
        self.create_test_case_button.click()
        self.project_test_case.select_option("TEST (TEST)")
        self.title_test_case.fill(name)
        self.priority_test_case.select_option("CRITICAL")
        self.status_test_case.select_option("ACTIVE")
        self.expected_result_test_case.fill("TEST")
        self.create_button.click()

    def edit_test_case(self):
        self.title_test_case.fill("123")
        self.priority_test_case.select_option("HIGH")
        self.status_test_case.select_option("DEPRECATED")
        self.expected_result_test_case.fill("123")
        self.save_changes_button.click()