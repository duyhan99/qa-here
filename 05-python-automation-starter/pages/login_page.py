from playwright.sync_api import Page


class LoginPage:
    """Everything the tests need to know about the login screen.

    If the screen changes, change this file and leave the tests alone.
    """

    def __init__(self, page: Page):
        self.page = page
        self.email = page.get_by_label("Email")
        self.password = page.get_by_label("Mật khẩu")
        self.login_button = page.get_by_role("button", name="Đăng nhập")
        self.logout_button = page.get_by_role("button", name="Đăng xuất")
        self.dashboard_title = page.get_by_role("heading", name="Tổng quan")

    def open(self):
        self.page.goto("/login")

    def submit(self, email, password):
        """Fill in the form and wait for the answer, whether login works or not."""
        self.email.fill(email)
        self.password.fill(password)
        # The demo loads a new page on every submit. Without this wait, a repeated
        # attempt could read the message left over from the one before.
        # If your app does not reload, wait for its login request instead:
        # page.expect_response("**/your-login-endpoint")
        with self.page.expect_navigation():
            self.login_button.click()

    def submit_times(self, count, email, password):
        for _ in range(count):
            self.submit(email, password)

    def message(self, text):
        return self.page.get_by_role("alert").filter(has_text=text)
