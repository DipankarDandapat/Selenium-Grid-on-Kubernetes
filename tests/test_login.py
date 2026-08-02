import time

import pytest
from src.utils.config import Config

@pytest.mark.login
@pytest.mark.smoke
@pytest.mark.browser("firefox")
class TestLogin:
    def test_login_with_valid_credentials(self, login_page, valid_credentials):
        login_page.open_login_page()
        time.sleep(30)
        login_page.login(valid_credentials["username"], valid_credentials["password"])
        assert login_page.is_login_successful(), "Login should be successful with valid credentials"
        assert login_page.is_logout_button_visible(), "Logout button should be visible after successful login"
        assert "Secure Area" in login_page.get_page_heading(), "Page heading should show 'Secure Area'"

    def test_login_with_invalid_credentials(self, login_page, invalid_credentials):
        login_page.open_login_page()
        time.sleep(30)
        login_page.login(invalid_credentials["username"], invalid_credentials["password"])
        assert login_page.is_login_failed(), "Login should fail with invalid credentials"
        assert "Your username is invalid" in login_page.get_flash_message(), "Error message should indicate invalid username"
