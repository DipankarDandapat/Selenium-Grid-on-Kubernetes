from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from src.utils.config import Config
from src.utils.logger import Logger

class DriverFactory:
    logger = Logger.get_logger("DriverFactory")

    @classmethod
    def create_driver(cls, browser: str = None) -> webdriver.Remote:
        browser = (browser or Config.BROWSER).lower()
        cls.logger.info(f"Creating Remote WebDriver | Browser: {browser} | Grid URL: {Config.GRID_URL}")
        
        if browser == "chrome":
            driver = cls._create_chrome_driver()
        elif browser == "firefox":
            driver = cls._create_firefox_driver()
        else:
            raise ValueError(f"Unsupported browser: '{browser}'. Supported: 'chrome', 'firefox'")
            
        driver.implicitly_wait(Config.IMPLICIT_WAIT)
        driver.set_page_load_timeout(60)
        cls.logger.info(f"WebDriver created successfully | Session ID: {driver.session_id}")
        return driver

    @classmethod
    def _create_chrome_driver(cls) -> webdriver.Remote:
        options = ChromeOptions()
        if Config.HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-infobars")
        options.add_argument("--disable-popup-blocking")
        options.add_argument(f"--window-size={Config.WINDOW_WIDTH},{Config.WINDOW_HEIGHT}")
        prefs = {
            "profile.default_content_setting_values.notifications": 2,
            "profile.default_content_settings.popups": 0,
            "download.default_directory": "/tmp/downloads",
        }
        options.add_experimental_option("prefs", prefs)
        return webdriver.Remote(command_executor=Config.GRID_URL, options=options)

    @classmethod
    def _create_firefox_driver(cls) -> webdriver.Remote:
        options = FirefoxOptions()
        if Config.HEADLESS:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument(f"--width={Config.WINDOW_WIDTH}")
        options.add_argument(f"--height={Config.WINDOW_HEIGHT}")
        return webdriver.Remote(command_executor=Config.GRID_URL, options=options)
