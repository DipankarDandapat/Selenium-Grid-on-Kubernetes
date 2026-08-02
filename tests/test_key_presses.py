import time

import pytest
from selenium.webdriver.common.keys import Keys

@pytest.mark.ui
@pytest.mark.regression
class TestKeyPresses:
    def test_press_tab_key(self, key_presses_page):
        key_presses_page.open_key_presses_page()
        time.sleep(30)
        key_presses_page.click_target_input()
        result = key_presses_page.press_tab()
        assert "TAB" in result.upper(), f"Result should contain 'TAB', got '{result}'"

    def test_press_enter_key(self, key_presses_page):
        key_presses_page.open_key_presses_page()
        time.sleep(30)
        key_presses_page.click_target_input()
        result = key_presses_page.press_enter()
        assert "ENTER" in result.upper(), f"Result should contain 'ENTER', got '{result}'"
