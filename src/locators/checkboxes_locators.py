from selenium.webdriver.common.by import By

class CheckboxesLocators:
    CHECKBOXES = (By.CSS_SELECTOR, "input[type='checkbox']")
    CHECKBOX_1 = (By.CSS_SELECTOR, "#checkboxes > input:nth-child(1)")
    CHECKBOX_2 = (By.CSS_SELECTOR, "#checkboxes > input:nth-child(3)")
    PAGE_HEADING = (By.TAG_NAME, "h3")
