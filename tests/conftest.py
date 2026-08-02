import os
import datetime
import pytest
from src.utils.driver_factory import DriverFactory
from src.utils.config import Config
from src.utils.logger import Logger
from src.pages.login_page import LoginPage
from src.pages.checkboxes_page import CheckboxesPage
from src.pages.dropdown_page import DropdownPage
from src.pages.dynamic_loading_page import DynamicLoadingPage
from src.pages.key_presses_page import KeyPressesPage

logger = Logger.get_logger("TestConftest")

@pytest.fixture
def driver(request):
    marker = request.node.get_closest_marker("browser")
    browser = marker.args[0] if marker else Config.BROWSER
    test_name = request.node.nodeid
    logger.info("=" * 60)
    logger.info(f"TEST START | {test_name}")
    logger.info(f"Grid: {Config.GRID_URL} | Browser: {browser}")
    logger.info("=" * 60)
    driver = DriverFactory.create_driver(browser)
    yield driver
    failed = request.node.rep_call.failed if hasattr(request.node, "rep_call") else False
    if failed:
        screenshot_dir = os.path.join(os.getcwd(), "reports", "screenshots")
        os.makedirs(screenshot_dir, exist_ok=True)
        safe_name = request.node.nodeid.replace("/", "_").replace("::", "_").replace(" ", "_")
        filepath = os.path.join(screenshot_dir, f"{safe_name}.png")
        driver.save_screenshot(filepath)
        logger.info(f"Failure screenshot saved: {filepath}")
    session_id = driver.session_id
    driver.quit()
    status = "FAILED" if failed else "PASSED"
    logger.info("=" * 60)
    logger.info(f"TEST END   | {test_name} | {status}")
    logger.info(f"WebDriver session closed | Session ID: {session_id}")
    logger.info("=" * 60)

@pytest.fixture
def login_page(driver):
    return LoginPage(driver)

@pytest.fixture
def checkboxes_page(driver):
    return CheckboxesPage(driver)

@pytest.fixture
def dropdown_page(driver):
    return DropdownPage(driver)

@pytest.fixture
def dynamic_loading_page(driver):
    return DynamicLoadingPage(driver)

@pytest.fixture
def key_presses_page(driver):
    return KeyPressesPage(driver)

@pytest.fixture
def valid_credentials():
    return {"username": Config.VALID_USERNAME, "password": Config.VALID_PASSWORD}

@pytest.fixture
def invalid_credentials():
    return {"username": "invalid_user", "password": "invalid_password"}

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
    if call.when == "call" and rep.failed:
        logger.error(f"TEST FAILED | {item.nodeid} | {rep.longreprtext if hasattr(rep, 'longreprtext') else ''}".strip(" |"))

def _is_main_process(config):
    """Returns True only for the main pytest controller, not xdist workers."""
    return not hasattr(config, "workerinput")

def pytest_configure(config):
    import os
    config.addinivalue_line("markers", "smoke: Smoke tests - critical path tests")
    config.addinivalue_line("markers", "regression: Regression tests - full test suite")
    config.addinivalue_line("markers", "login: Login related tests")
    config.addinivalue_line("markers", "ui: UI interaction tests")
    config.addinivalue_line("markers", "browser(name): Run test on specific browser (chrome or firefox)")

    if not _is_main_process(config):
        return

    log_path = os.path.join(os.getcwd(), "reports", "test-output.log")
    os.makedirs(os.path.join(os.getcwd(), "reports"), exist_ok=True)
    open(log_path, "w").close()
    Logger._file_initialized = False
    Logger._setup_root_logger(log_file=log_path)
    config._session_start_time = datetime.datetime.now()
    logger.info("=" * 60)
    logger.info(f"TEST SESSION STARTED : {config._session_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    Config.print_config()

def pytest_sessionfinish(session, exitstatus):
    if not _is_main_process(session.config):
        return

    end_time = datetime.datetime.now()
    start_time = getattr(session.config, "_session_start_time", end_time)
    duration = end_time - start_time
    total_seconds = int(duration.total_seconds())
    duration_str = f"{total_seconds // 60}m {total_seconds % 60}s"

    logger.info("=" * 60)
    logger.info(f"TEST SESSION ENDED   : {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"TOTAL DURATION       : {duration_str}")
    logger.info("=" * 60)
