from src.pages.base_page import BasePage
from src.locators.checkboxes_locators import CheckboxesLocators
from src.utils.config import Config

class CheckboxesPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

    def open_checkboxes_page(self) -> None:
        self.navigate_to(f"{Config.BASE_URL}/checkboxes")

    def get_all_checkboxes(self) -> list:
        return self.find_elements(CheckboxesLocators.CHECKBOXES)

    def is_checkbox_checked(self, index: int) -> bool:
        checkboxes = self.get_all_checkboxes()
        if index < len(checkboxes):
            return checkboxes[index].is_selected()
        raise IndexError(f"Checkbox index {index} out of range")

    def check_checkbox(self, index: int) -> None:
        checkboxes = self.get_all_checkboxes()
        if not checkboxes[index].is_selected():
            checkboxes[index].click()
            self.logger.info(f"Checked checkbox at index {index}")

    def uncheck_checkbox(self, index: int) -> None:
        checkboxes = self.get_all_checkboxes()
        if checkboxes[index].is_selected():
            checkboxes[index].click()
            self.logger.info(f"Unchecked checkbox at index {index}")

    def toggle_checkbox(self, index: int) -> None:
        checkboxes = self.get_all_checkboxes()
        checkboxes[index].click()

    def check_all_checkboxes(self) -> None:
        checkboxes = self.get_all_checkboxes()
        for i, cb in enumerate(checkboxes):
            if not cb.is_selected():
                cb.click()
                self.logger.info(f"Checked checkbox at index {i}")

    def uncheck_all_checkboxes(self) -> None:
        checkboxes = self.get_all_checkboxes()
        for i, cb in enumerate(checkboxes):
            if cb.is_selected():
                cb.click()
                self.logger.info(f"Unchecked checkbox at index {i}")

    def get_checkbox_count(self) -> int:
        return len(self.get_all_checkboxes())
