from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class LoginPage:
    PATH = "/login"
    USER = (By.ID, "username")
    PASSWORD = (By.ID, "password")
    SUBMIT = (By.CSS_SELECTOR, "#login button")
    FLASH = (By.ID, "flash")

    def __init__(self, driver, base_url, wait):
        self.driver = driver
        self.base_url = base_url
        self.wait = wait

    def open(self):
        self.driver.get(self.base_url + self.PATH)
        return self

    def fill(self, username, password):
        self.driver.find_element(*self.USER).send_keys(username)
        self.driver.find_element(*self.PASSWORD).send_keys(password)
        return self

    def submit_valid(self):
        self.driver.find_element(*self.SUBMIT).click()
        self.wait.until(EC.url_matches(r"/secure/?$"))
        return SecurePage(self.driver, self.base_url, self.wait)

    def submit_invalid(self):
        self.driver.find_element(*self.SUBMIT).click()
        return self

    def message(self):
        return self.wait.until(EC.visibility_of_element_located(self.FLASH)).text


class SecurePage:
    LOGOUT = (By.LINK_TEXT, "Logout")
    HEADING = (By.TAG_NAME, "h2")

    def __init__(self, driver, base_url, wait):
        self.driver = driver
        self.base_url = base_url
        self.wait = wait

    def heading(self):
        return self.wait.until(EC.visibility_of_element_located(self.HEADING)).text

    def logout(self):
        self.wait.until(EC.element_to_be_clickable(self.LOGOUT)).click()
        self.wait.until(EC.url_matches(r"/login/?$"))
        return LoginPage(self.driver, self.base_url, self.wait)


class AddRemovePage:
    ADD = (By.CSS_SELECTOR, ".example > button")
    DELETE = (By.CSS_SELECTOR, "#elements button")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url

    def open(self):
        self.driver.get(self.base_url + "/add_remove_elements/")
        return self

    def add(self, count):
        for _ in range(count):
            self.driver.find_element(*self.ADD).click()
        return self

    def delete_last(self):
        self.driver.find_elements(*self.DELETE)[-1].click()
        return self

    def count(self):
        return len(self.driver.find_elements(*self.DELETE))
