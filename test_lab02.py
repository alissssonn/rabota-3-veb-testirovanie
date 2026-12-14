import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

START = (By.CSS_SELECTOR, "#start button")
FINISH = (By.ID, "finish")
CHECKBOX = (By.CSS_SELECTOR, "#checkbox-example input[type='checkbox']")
CHECKBOX_BUTTON = (By.CSS_SELECTOR, "#checkbox-example button")
FIELD = (By.CSS_SELECTOR, "#input-example input")
FIELD_BUTTON = (By.CSS_SELECTOR, "#input-example button")


@pytest.mark.parametrize("path", ["1", "2"])
def test_loading_message(driver, wait, base_url, path):
    driver.get(f"{base_url}/dynamic_loading/{path}")
    # Wait until Start can be clicked.
    wait.until(EC.element_to_be_clickable(START)).click()
    # Wait until the resulting message is visible.
    assert wait.until(EC.visibility_of_element_located(FINISH)).text == "Hello World!"


def test_loading_before_completion(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_loading/2")
    # Wait until Start can be clicked.
    wait.until(EC.element_to_be_clickable(START)).click()
    # Wait for the loading indicator before inspecting the unfinished state.
    wait.until(EC.visibility_of_element_located((By.ID, "loading")))
    assert not any(element.is_displayed() for element in driver.find_elements(*FINISH))
    # Wait for the message to confirm that the transition completed.
    wait.until(EC.visibility_of_element_located(FINISH))


def test_restore_and_tick_checkbox(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_controls")
    # Wait until Remove can be clicked.
    wait.until(EC.element_to_be_clickable(CHECKBOX_BUTTON)).click()
    # Wait for the checkbox to disappear and the Add action to become available.
    wait.until(EC.invisibility_of_element_located(CHECKBOX))
    wait.until(EC.element_to_be_clickable(CHECKBOX_BUTTON)).click()
    # Wait for the restored checkbox to be actionable.
    wait.until(EC.element_to_be_clickable(CHECKBOX)).click()
    # Wait until checked.
    assert wait.until(EC.element_located_to_be_selected(CHECKBOX))


def test_enable_field_and_type(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_controls")
    # Wait until Enable can be clicked.
    wait.until(EC.element_to_be_clickable(FIELD_BUTTON)).click()
    # Wait until the field accepts input.
    field = wait.until(EC.element_to_be_clickable(FIELD))
    field.send_keys("Variant 7")
    assert field.get_property("value") == "Variant 7"


def test_disable_field(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_controls")
    # Wait until Enable can be clicked and the field is enabled afterward.
    wait.until(EC.element_to_be_clickable(FIELD_BUTTON)).click()
    wait.until(EC.element_to_be_clickable(FIELD))
    # Wait until Disable can be clicked and the field becomes disabled.
    wait.until(EC.element_to_be_clickable(FIELD_BUTTON)).click()
    assert wait.until(lambda browser: not browser.find_element(*FIELD).is_enabled())
