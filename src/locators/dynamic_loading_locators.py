from selenium.webdriver.common.by import By

class DynamicLoadingLocators:
    START_BUTTON = (By.CSS_SELECTOR, "#start button")
    FINISH_TEXT = (By.ID, "finish")
    LOADING_INDICATOR = (By.ID, "loading")
    PAGE_HEADING = (By.TAG_NAME, "h3")
