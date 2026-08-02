from selenium.webdriver.common.by import By

class LoginLocators:
    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    LOGOUT_BUTTON = (By.CSS_SELECTOR, "a.button.secondary.radius")
    SUCCESS_MESSAGE = (By.ID, "flash")
    PAGE_HEADING = (By.TAG_NAME, "h2")
    SUBHEADING = (By.CSS_SELECTOR, "h4.subheader")
