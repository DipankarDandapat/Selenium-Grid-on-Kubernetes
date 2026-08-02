from src.pages.base_page import BasePage
from src.locators.dynamic_loading_locators import DynamicLoadingLocators
from src.utils.config import Config

class DynamicLoadingPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

    def open_dynamic_loading_page(self, render_type: int = 1) -> None:
        self.navigate_to(f"{Config.BASE_URL}/dynamic_loading/{render_type}")

    def click_start_button(self) -> None:
        self.click(DynamicLoadingLocators.START_BUTTON)

    def is_loading_indicator_visible(self) -> bool:
        return self.is_element_visible(DynamicLoadingLocators.LOADING_INDICATOR)

    def wait_for_loading_to_complete(self, timeout: int = 15) -> None:
        self.wait_for_element_invisible(DynamicLoadingLocators.LOADING_INDICATOR, timeout=timeout)

    def get_finish_text(self) -> str:
        element = self.wait_for_element_visible(DynamicLoadingLocators.FINISH_TEXT, timeout=15)
        return element.text

    def is_finish_text_displayed(self) -> bool:
        return self.is_element_visible(DynamicLoadingLocators.FINISH_TEXT)

    def trigger_dynamic_content_and_wait(self) -> str:
        self.logger.info("Triggering dynamic content loading")
        self.click_start_button()
        self.wait_for_loading_to_complete()
        result = self.get_finish_text()
        self.logger.info(f"Dynamic content loaded: '{result}'")
        return result
