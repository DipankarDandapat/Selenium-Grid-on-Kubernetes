import time

import pytest

@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.browser("chrome")
class TestCheckboxes:
    def test_check_all_checkboxes(self, checkboxes_page):

        checkboxes_page.open_checkboxes_page()
        time.sleep(30)
        assert checkboxes_page.get_checkbox_count() >= 2, "There should be at least 2 checkboxes"
        checkboxes_page.check_all_checkboxes()
        for i in range(checkboxes_page.get_checkbox_count()):
            assert checkboxes_page.is_checkbox_checked(i), f"Checkbox at index {i} should be checked"

    def test_uncheck_all_checkboxes(self, checkboxes_page):

        checkboxes_page.open_checkboxes_page()
        time.sleep(30)
        checkboxes_page.check_all_checkboxes()
        checkboxes_page.uncheck_all_checkboxes()
        for i in range(checkboxes_page.get_checkbox_count()):
            assert not checkboxes_page.is_checkbox_checked(i), f"Checkbox at index {i} should be unchecked"
