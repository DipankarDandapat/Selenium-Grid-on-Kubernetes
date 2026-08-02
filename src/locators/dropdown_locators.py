from selenium.webdriver.common.by import By

class DropdownLocators:
    DROPDOWN_LIST = (By.ID, "dropdown")
    ALL_OPTIONS = (By.CSS_SELECTOR, "#dropdown option")
    PAGE_HEADING = (By.TAG_NAME, "h3")
