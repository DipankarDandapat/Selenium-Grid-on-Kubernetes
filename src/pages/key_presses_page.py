from selenium.webdriver.common.keys import Keys
from src.pages.base_page import BasePage
from src.locators.key_presses_locators import KeyPressesLocators
from src.utils.config import Config

class KeyPressesPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

    def open_key_presses_page(self) -> None:
        self.navigate_to(f"{Config.BASE_URL}/key_presses")

    def click_target_input(self) -> None:
        self.click(KeyPressesLocators.TARGET_INPUT)

    def press_key(self, key) -> None:
        element = self.wait_for_element_visible(KeyPressesLocators.TARGET_INPUT)
        element.send_keys(key)
        self.logger.info(f"Pressed key: {key}")

    def type_text(self, text: str) -> None:
        element = self.wait_for_element_visible(KeyPressesLocators.TARGET_INPUT)
        element.send_keys(text)

    def get_result_text(self) -> str:
        return self.get_text(KeyPressesLocators.RESULT_TEXT)

    def get_result_text_after_key_press(self, key) -> str:
        self.press_key(key)
        return self.get_result_text()

    def press_tab(self) -> str:
        return self.get_result_text_after_key_press(Keys.TAB)

    def press_enter(self) -> str:
        return self.get_result_text_after_key_press(Keys.ENTER)

    def press_escape(self) -> str:
        return self.get_result_text_after_key_press(Keys.ESCAPE)

    def press_space(self) -> str:
        return self.get_result_text_after_key_press(Keys.SPACE)
