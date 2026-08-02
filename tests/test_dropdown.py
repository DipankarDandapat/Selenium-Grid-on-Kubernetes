import time

import pytest

@pytest.mark.ui
@pytest.mark.regression
class TestDropdown:
    def test_select_option_by_visible_text(self, dropdown_page):
        dropdown_page.open_dropdown_page()
        time.sleep(30)
        expected_option = "Option 1"
        dropdown_page.select_option_by_visible_text(expected_option)
        actual_option = dropdown_page.get_selected_option_text()
        assert actual_option == expected_option, f"Selected option should be '{expected_option}', got '{actual_option}'"

    def test_select_option_by_value(self, dropdown_page):
        dropdown_page.open_dropdown_page()
        time.sleep(30)
        expected_value = "2"
        expected_text = "Option 2"
        dropdown_page.select_option_by_value(expected_value)
        actual_value = dropdown_page.get_selected_option_value()
        actual_text = dropdown_page.get_selected_option_text()
        assert actual_value == expected_value, f"Selected value should be '{expected_value}', got '{actual_value}'"
        assert actual_text == expected_text, f"Selected text should be '{expected_text}', got '{actual_text}'"
