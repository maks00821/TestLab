class LoginPage:

    def __init__(self, page):
        self.page = page

        self.username = page.get_by_placeholder("admin@testlab.com")
        self.password = page.locator('#login-password')
        self.login_button = page.get_by_role("button", name="Login")

        self.logout_button = page.get_by_role("button", name="Logout")

    def login(self, username, password):
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()

    def logout(self):
        self.logout_button.click()