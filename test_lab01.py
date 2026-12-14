import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

FLASH = (By.ID, "flash")

USER = "tomsmith"
PASSWORD = "SuperSecretPassword!"


@pytest.fixture(autouse=True)
def implicit_wait(driver):
    driver.implicitly_wait(5)


def submit(driver, base_url, user, password):
    driver.get(f"{base_url}/login")
    if user:
        driver.find_element(By.ID, "username").send_keys(user)
    if password:
        driver.find_element(By.NAME, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "#login button").click()


def add_elements(driver, base_url, number):
    driver.get(f"{base_url}/add_remove_elements/")
    # The Add button sits directly in the example, outside the Delete container.
    add = driver.find_element(By.CSS_SELECTOR, ".example > button")
    for _ in range(number):
        add.click()


def test_valid_login(driver, base_url, wait):
    submit(driver, base_url, USER, PASSWORD)
    assert wait.until(EC.url_matches(r"/secure/?$"))
    assert "Secure Area" in driver.find_element(By.TAG_NAME, "h2").text


def test_invalid_password(driver, base_url, wait):
    submit(driver, base_url, USER, "wrong")
    message = (By.CLASS_NAME, "flash")
    assert wait.until(EC.text_to_be_present_in_element(
        message, "Your password is invalid!"
    ))


def test_empty_login(driver, base_url, wait):
    submit(driver, base_url, "", "")
    assert wait.until(EC.text_to_be_present_in_element(
        FLASH, "Your username is invalid!"
    ))


def test_logout(driver, base_url, wait):
    submit(driver, base_url, USER, PASSWORD)
    wait.until(EC.url_matches(r"/secure/?$"))
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Logout"))).click()
    assert wait.until(EC.url_matches(r"/login/?$"))


@pytest.mark.parametrize("index", [1, 2])
def test_checkbox_toggle(driver, base_url, index):
    driver.get(f"{base_url}/checkboxes")
    # XPath restricts positional selection to the checkbox form.
    element = driver.find_element(By.XPATH, f'//*[@id="checkboxes"]/input[{index}]')
    for expected in [True, False]:
        if element.is_selected() != expected:
            element.click()
        assert element.is_selected() == expected


def test_add_element(driver, base_url):
    add_elements(driver, base_url, 1)
    assert driver.find_element(By.CLASS_NAME, "added-manually").is_displayed()


def test_delete_element(driver, base_url):
    add_elements(driver, base_url, 1)
    driver.find_element(By.CSS_SELECTOR, "#elements button").click()
    assert driver.find_element(By.ID, "elements").text == ""


def test_added_count(driver, base_url):
    add_elements(driver, base_url, 3)
    container = driver.find_element(By.ID, "elements")
    assert len(container.find_elements(By.TAG_NAME, "button")) == 3
