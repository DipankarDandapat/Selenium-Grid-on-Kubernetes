from src.pages.base_page import BasePage
from src.locators.login_locators import LoginLocators
from src.utils.config import Config

class LoginPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

    def open_login_page(self) -> None:
        self.navigate_to(f"{Config.BASE_URL}/login")

    def enter_username(self, username: str) -> None:
        self.type_text(LoginLocators.USERNAME_INPUT, username)

    def enter_password(self, password: str) -> None:
        self.type_text(LoginLocators.PASSWORD_INPUT, password)

    def click_login_button(self) -> None:
        self.click(LoginLocators.LOGIN_BUTTON)

    def login(self, username: str, password: str) -> None:
        self.logger.info(f"Logging in with username: {username}")
        self.enter_username(username)
        self.enter_password(password)
        self.click_login_button()

    def login_with_valid_credentials(self) -> None:
        self.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)

    def click_logout_button(self) -> None:
        self.click(LoginLocators.LOGOUT_BUTTON)

    def get_flash_message(self) -> str:
        return self.get_text(LoginLocators.SUCCESS_MESSAGE).strip()

    def is_login_successful(self) -> bool:
        message = self.get_flash_message()
        is_success = "You logged into a secure area" in message
        self.logger.info(f"Login successful: {is_success}")
        return is_success

    def is_login_failed(self) -> bool:
        message = self.get_flash_message()
        is_failed = "Your username is invalid" in message
        self.logger.info(f"Login failed (invalid credentials): {is_failed}")
        return is_failed

    def is_logout_successful(self) -> bool:
        message = self.get_flash_message()
        is_success = "You logged out of the secure area" in message
        return is_success

    def is_logout_button_visible(self) -> bool:
        return self.is_element_visible(LoginLocators.LOGOUT_BUTTON)

    def get_page_heading(self) -> str:
        return self.get_text(LoginLocators.PAGE_HEADING)
