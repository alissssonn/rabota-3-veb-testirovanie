import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

LOGIN_CASES = [
    pytest.param("tomsmith", "SuperSecretPassword!",
                 "You logged into a secure area!", id="valid"),
    pytest.param("tomsmith", "wrong", "Your password is invalid!", id="wrong-password"),
    pytest.param("unknown", "wrong", "Your username is invalid!", id="unknown-user"),
    pytest.param("", "wrong", "Your username is invalid!", id="empty-user"),
    pytest.param("tomsmith", "", "Your password is invalid!", id="empty-password"),
]


@pytest.mark.parametrize("username,password,expected", LOGIN_CASES)
def test_login_cases(driver, base_url, wait, username, password, expected):
    driver.get(f"{base_url}/login")
    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "#login button").click()
    flash = wait.until(EC.visibility_of_element_located((By.ID, "flash")))
    assert expected in flash.text


@pytest.mark.parametrize("index,desired,expected", [
    pytest.param(0, True, True, id="select-first"),
    pytest.param(1, False, False, id="clear-second"),
])
def test_checkbox_cases(driver, base_url, index, desired, expected):
    driver.get(f"{base_url}/checkboxes")
    checkbox = driver.find_elements(By.CSS_SELECTOR, "#checkboxes input")[index]
    if checkbox.is_selected() != desired:
        checkbox.click()
    assert checkbox.is_selected() == expected


@pytest.mark.parametrize("path_code,expected", [
    pytest.param(200, 200, id="http-200"),
    pytest.param(404, 404, id="http-404"),
    pytest.param(500, 500, id="http-500"),
])
def test_http_cases(base_url, timeout, path_code, expected):
    response = requests.get(f"{base_url}/status_codes/{path_code}", timeout=timeout)
    assert response.status_code == expected
    assert f"This page returned a {expected} status code" in response.text
