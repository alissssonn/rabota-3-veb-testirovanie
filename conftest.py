import base64
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
import pytest_html
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait

from login_network_trace import LoginNetworkTrace


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("BASE_URL", "https://the-internet.herokuapp.com").rstrip("/")


@pytest.fixture(scope="session")
def browser_name():
    return os.getenv("BROWSER", "chrome").lower()


@pytest.fixture(scope="session")
def timeout():
    return float(os.getenv("WAIT_TIMEOUT", "10"))


@pytest.fixture
def download_dir():
    root = os.getenv("DOWNLOAD_ROOT")
    if root:
        Path(root).mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="lab07-download-", dir=root) as directory:
        yield Path(directory).resolve()


@pytest.fixture
def upload_dir():
    root = os.getenv("UPLOAD_ROOT")
    if root:
        Path(root).mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="lab07-upload-", dir=root) as directory:
        yield Path(directory)


@pytest.fixture
def driver(browser_name, download_dir, base_url, request):
    if request.node.name == "test_drag_and_drop":
        browser_name = os.getenv("DRAG_BROWSER", browser_name).lower()
    headless = os.getenv("HEADLESS", "0") == "1"
    trace_names = ("login", "logout", "password", "empty_fields", "notification")
    trace_enabled = (
        browser_name == "firefox"
        and bool(os.getenv("LOGIN_TRACE_FILE"))
        and any(name in request.node.name for name in trace_names)
    )
    if browser_name == "chrome":
        options = webdriver.ChromeOptions()
        options.page_load_strategy = "eager"
        options.add_experimental_option(
            "prefs",
            {
                "download.default_directory": str(download_dir),
                "download.prompt_for_download": False,
            },
        )
        if headless:
            options.add_argument("--headless=new")
        browser = webdriver.Chrome(options=options)
    elif browser_name == "firefox":
        options = webdriver.FirefoxOptions()
        options.enable_bidi = trace_enabled
        if os.getenv("FIREFOX_HTTP1", "0") == "1":
            options.set_preference("network.http.http2.enabled", False)
            options.set_preference("network.http.http3.enable", False)
        options.page_load_strategy = (
            "normal" if trace_enabled and os.getenv("LOGIN_SETTLE_PAGE") == "1"
            else "eager"
        )
        options.set_preference("browser.download.folderList", 2)
        options.set_preference("browser.download.useDownloadDir", True)
        options.set_preference("browser.download.dir", str(download_dir))
        options.set_preference(
            "browser.helperApps.neverAsk.saveToDisk",
            "application/octet-stream,text/plain,application/pdf,image/png,image/jpeg",
        )
        if headless:
            options.add_argument("-headless")
        browser = webdriver.Firefox(options=options)
    else:
        raise pytest.UsageError("BROWSER must be chrome or firefox")
    try:
        if browser_name == "chrome" and os.getenv("FRESH_RESPONSES", "0") == "1":
            browser.execute_cdp_cmd("Network.enable", {})
            browser.execute_cdp_cmd("Network.setCacheDisabled", {"cacheDisabled": True})
            browser.execute_cdp_cmd(
                "Network.setExtraHTTPHeaders",
                {"headers": {"Cache-Control": "no-cache"}},
            )
        browser.set_window_size(1280, 900)
        browser.set_page_load_timeout(float(os.getenv("PAGE_TIMEOUT", "60")))
        if trace_enabled:
            browser.login_trace = LoginNetworkTrace(browser, base_url)
        yield browser
    finally:
        browser.quit()


@pytest.fixture
def wait(driver, timeout):
    return WebDriverWait(driver, timeout)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if report.when != "call":
        return report
    browser = item.funcargs.get("driver")
    if browser is None:
        return report
    if hasattr(browser, "login_trace"):
        try:
            browser.login_trace.write(
                os.environ["LOGIN_TRACE_FILE"], item.nodeid, report.outcome, browser.current_url
            )
        except Exception as error:
            report.sections.append(("Network trace error", str(error)))
    if not report.failed:
        return report
    directory = Path("artifacts/screenshots")
    directory.mkdir(parents=True, exist_ok=True)
    try:
        screenshot = browser.get_screenshot_as_png()
        (directory / f"{item.name}.png").write_bytes(screenshot)
        extras = getattr(report, "extras", [])
        extras.append(pytest_html.extras.png(base64.b64encode(screenshot).decode()))
        report.extras = extras
    except Exception as error:
        report.sections.append(("Screenshot error", str(error)))
    return report
