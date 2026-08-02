from selenium.webdriver.support.ui import Select
from src.pages.base_page import BasePage
from src.locators.dropdown_locators import DropdownLocators
from src.utils.config import Config

class DropdownPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

    def open_dropdown_page(self) -> None:
        self.navigate_to(f"{Config.BASE_URL}/dropdown")

    def get_dropdown_element(self):
        return self.wait_for_element_visible(DropdownLocators.DROPDOWN_LIST)

    def get_select_object(self) -> Select:
        return Select(self.get_dropdown_element())

    def select_option_by_visible_text(self, text: str) -> None:
        select = self.get_select_object()
        select.select_by_visible_text(text)
        self.logger.info(f"Selected option by text: '{text}'")

    def select_option_by_value(self, value: str) -> None:
        select = self.get_select_object()
        select.select_by_value(value)
        self.logger.info(f"Selected option by value: '{value}'")

    def select_option_by_index(self, index: int) -> None:
        select = self.get_select_object()
        select.select_by_index(index)

    def get_selected_option_text(self) -> str:
        select = self.get_select_object()
        return select.first_selected_option.text

    def get_selected_option_value(self) -> str:
        select = self.get_select_object()
        return select.first_selected_option.get_attribute("value")

    def get_all_options(self) -> list:
        select = self.get_select_object()
        return [option.text for option in select.options]

    def get_option_count(self) -> int:
        select = self.get_select_object()
        return len(select.options)

    def is_option_selected(self, option_text: str) -> bool:
        return self.get_selected_option_text() == option_text
