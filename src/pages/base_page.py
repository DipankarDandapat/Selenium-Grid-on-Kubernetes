from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from src.utils.config import Config
from src.utils.logger import Logger

class BasePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)
        self.logger = Logger.get_logger(self.__class__.__name__)

    def navigate_to(self, url: str) -> None:
        self.logger.info(f"Navigating to: {url}")
        self.driver.get(url)

    def get_current_url(self) -> str:
        return self.driver.current_url

    def get_page_title(self) -> str:
        return self.driver.title

    def refresh_page(self) -> None:
        self.logger.info("Refreshing page")
        self.driver.refresh()

    def find_element(self, locator: tuple):
        return self.driver.find_element(*locator)

    def find_elements(self, locator: tuple) -> list:
        return self.driver.find_elements(*locator)

    def wait_for_element_visible(self, locator: tuple, timeout: int = None):
        wait = WebDriverWait(self.driver, timeout or Config.EXPLICIT_WAIT)
        element = wait.until(EC.visibility_of_element_located(locator))
        return element

    def wait_for_element_clickable(self, locator: tuple, timeout: int = None):
        wait = WebDriverWait(self.driver, timeout or Config.EXPLICIT_WAIT)
        element = wait.until(EC.element_to_be_clickable(locator))
        return element

    def wait_for_element_present(self, locator: tuple, timeout: int = None):
        wait = WebDriverWait(self.driver, timeout or Config.EXPLICIT_WAIT)
        element = wait.until(EC.presence_of_element_located(locator))
        return element

    def wait_for_element_invisible(self, locator: tuple, timeout: int = None) -> bool:
        wait = WebDriverWait(self.driver, timeout or Config.EXPLICIT_WAIT)
        result = wait.until(EC.invisibility_of_element_located(locator))
        return result

    def wait_for_text_in_element(self, locator: tuple, text: str, timeout: int = None):
        wait = WebDriverWait(self.driver, timeout or Config.EXPLICIT_WAIT)
        return wait.until(EC.text_to_be_present_in_element(locator, text))

    def click(self, locator: tuple) -> None:
        element = self.wait_for_element_clickable(locator)
        element.click()
        self.logger.info(f"Clicked element: {locator}")

    def click_element(self, element) -> None:
        element.click()
        self.logger.info(f"Clicked element: {element}")

    def type_text(self, locator: tuple, text: str, clear_first: bool = True) -> None:
        element = self.wait_for_element_visible(locator)
        if clear_first:
            element.clear()
        element.send_keys(text)
        self.logger.info(f"Typed '{text}' into: {locator}")

    def type_text_and_enter(self, locator: tuple, text: str) -> None:
        from selenium.webdriver.common.keys import Keys
        element = self.wait_for_element_visible(locator)
        element.clear()
        element.send_keys(text)
        element.send_keys(Keys.RETURN)
        self.logger.info(f"Typed '{text}' + ENTER into: {locator}")

    def get_text(self, locator: tuple) -> str:
        element = self.wait_for_element_visible(locator)
        text = element.text
        self.logger.debug(f"Text from {locator}: '{text}'")
        return text

    def get_attribute(self, locator: tuple, attribute: str) -> str:
        element = self.wait_for_element_present(locator)
        value = element.get_attribute(attribute)
        return value

    def is_element_visible(self, locator: tuple, timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def is_element_present(self, locator: tuple, timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def is_element_selected(self, locator: tuple) -> bool:
        element = self.wait_for_element_present(locator)
        return element.is_selected()

    def is_element_enabled(self, locator: tuple) -> bool:
        element = self.wait_for_element_present(locator)
        return element.is_enabled()

    def take_screenshot(self, filename: str) -> str:
        import os
        screenshot_dir = os.path.join(os.getcwd(), "reports", "screenshots")
        os.makedirs(screenshot_dir, exist_ok=True)
        filepath = os.path.join(screenshot_dir, filename)
        if self.driver.save_screenshot(filepath):
            self.logger.info(f"Screenshot saved: {filepath}")
        return filepath

    def execute_javascript(self, script: str, *args):
        return self.driver.execute_script(script, *args)

    def scroll_to_element(self, locator: tuple) -> None:
        element = self.wait_for_element_present(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
