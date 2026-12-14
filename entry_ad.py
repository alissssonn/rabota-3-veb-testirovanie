from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class EntryAdPage:
    TITLE = (
        By.XPATH,
        "//*[not(*) and translate(normalize-space(), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz') "
        "= 'this is a modal window']",
    )
    CLOSE = (By.XPATH, "//*[not(*) and normalize-space() = 'Close']")

    def __init__(self, driver, base_url, wait):
        self.driver = driver
        self.base_url = base_url
        self.wait = wait

    def open(self):
        self.driver.get(f"{self.base_url}/entry_ad")
        self.wait.until(
            lambda browser: browser.execute_script("return document.readyState") == "complete",
            "The Entry Ad document and its scripts did not finish loading",
        )
        return self

    def refresh(self):
        document = self.driver.find_element(By.TAG_NAME, "html")
        if self.driver.capabilities.get("browserName") == "chrome":
            # Request a fresh response while retaining the browser session.
            self.driver.execute_cdp_cmd("Page.reload", {"ignoreCache": True})
        else:
            self.driver.refresh()
        self.wait.until(EC.staleness_of(document))
        self.wait.until(
            lambda browser: browser.execute_script("return document.readyState") == "complete",
            "The refreshed Entry Ad page did not finish loading",
        )
        self.wait.until(EC.visibility_of_element_located((By.LINK_TEXT, "click here")))
        return self

    def title(self):
        titles = self.wait.until(EC.visibility_of_any_elements_located(self.TITLE))
        return titles[0].text

    def close(self):
        button = self.wait.until(EC.element_to_be_clickable(self.CLOSE))
        original = self._session_cookie_value()
        started_at = self.driver.execute_script("return performance.now()")
        button.click()
        self.wait.until(
            lambda browser: browser.execute_script(
                """
                const url = new URL("/entry_ad", location.href).href;
                return performance.getEntriesByName(url, "resource").some(
                    entry => ["fetch", "xmlhttprequest"].includes(entry.initiatorType)
                        && entry.startTime >= arguments[0]
                        && entry.responseEnd > 0
                        && (!entry.responseStatus
                            || (entry.responseStatus >= 200
                                && entry.responseStatus < 300)));
                """,
                started_at,
            ),
            "No completed session update request after clicking Close",
        )

        def session_updated(_):
            current = self._session_cookie_value()
            return current is not None and current != original

        self.wait.until(session_updated, "The Entry Ad session cookie did not update")
        self.wait.until(EC.invisibility_of_element_located(self.TITLE))
        return self

    def reload_details(self):
        navigation = self.driver.execute_script(
            "const nav = performance.getEntriesByType('navigation')[0]; "
            "return nav ? {type: nav.type, status: nav.responseStatus} : {};"
        )
        cookie_names = sorted(cookie["name"] for cookie in self.driver.get_cookies())
        return f"navigation={navigation}, cookie names={cookie_names}"

    def remains_hidden(self, observation_seconds=3):
        try:
            WebDriverWait(self.driver, observation_seconds).until(
                EC.visibility_of_any_elements_located(self.TITLE)
            )
        except TimeoutException:
            return True
        return False

    def reset_ad_state(self):
        self.driver.delete_all_cookies()
        self.driver.execute_script("localStorage.clear(); sessionStorage.clear();")
        return self

    def _session_cookie_value(self):
        session = self.driver.get_cookie("rack.session")
        return session["value"] if session else None
