import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


BODY = (By.TAG_NAME, "body")
FRAME_CONTENT = (By.ID, "content")


def frame_text(wait, driver, locator, expected):
    wait.until(EC.text_to_be_present_in_element(locator, expected))
    return driver.find_element(*locator).text.strip()


@pytest.mark.parametrize("name,expected", [
    ("frame-left", "LEFT"),
    ("frame-middle", "MIDDLE"),
    ("frame-right", "RIGHT"),
])
def test_nested_frame_contents(driver, wait, base_url, name, expected):
    driver.get(f"{base_url}/nested_frames")
    try:
        wait.until(EC.frame_to_be_available_and_switch_to_it("frame-top"))
        wait.until(EC.frame_to_be_available_and_switch_to_it(name))
        assert frame_text(wait, driver, BODY, expected) == expected
        driver.switch_to.parent_frame()
        assert len(driver.find_elements(By.TAG_NAME, "frame")) == 3
    finally:
        driver.switch_to.default_content()


def test_restore_top_level_from_nested_frames(driver, wait, base_url):
    driver.get(f"{base_url}/nested_frames")
    try:
        wait.until(EC.frame_to_be_available_and_switch_to_it("frame-top"))
        wait.until(EC.frame_to_be_available_and_switch_to_it("frame-middle"))
        assert frame_text(wait, driver, FRAME_CONTENT, "MIDDLE") == "MIDDLE"
    finally:
        driver.switch_to.default_content()
    assert driver.find_element(By.NAME, "frame-top").tag_name == "frame"
    try:
        wait.until(EC.frame_to_be_available_and_switch_to_it("frame-bottom"))
        assert frame_text(wait, driver, BODY, "BOTTOM") == "BOTTOM"
    finally:
        driver.switch_to.default_content()


@pytest.mark.parametrize("button,dialog_text,action,expected", [
    ("Click for JS Alert", "I am a JS Alert", "accept",
     "You successfully clicked an alert"),
    ("Click for JS Confirm", "I am a JS Confirm", "accept", "You clicked: Ok"),
    ("Click for JS Confirm", "I am a JS Confirm", "dismiss", "You clicked: Cancel"),
    ("Click for JS Prompt", "I am a JS prompt", "type", "You entered: Variant 7"),
])
def test_javascript_dialog(driver, wait, base_url, button, dialog_text, action, expected):
    driver.get(f"{base_url}/javascript_alerts")
    driver.find_element(By.XPATH, f'//button[normalize-space()="{button}"]').click()
    alert = wait.until(EC.alert_is_present())
    actual = alert.text
    if action == "dismiss":
        alert.dismiss()
    else:
        if action == "type":
            alert.send_keys("Variant 7")
        alert.accept()
    assert actual.casefold() == dialog_text.casefold()
    assert driver.find_element(By.ID, "result").text == expected


def test_restore_original_window(driver, wait, base_url):
    driver.get(f"{base_url}/windows")
    original = driver.current_window_handle
    existing = driver.window_handles
    driver.find_element(By.LINK_TEXT, "Click Here").click()
    wait.until(EC.new_window_is_opened(existing))
    child = next(handle for handle in driver.window_handles if handle not in existing)
    try:
        driver.switch_to.window(child)
        assert frame_text(wait, driver, (By.TAG_NAME, "h3"), "New Window") == "New Window"
    finally:
        try:
            driver.close()
        finally:
            driver.switch_to.window(original)
    assert driver.current_window_handle == original
    assert driver.window_handles == [original]
    assert frame_text(wait, driver, (By.TAG_NAME, "h3"), "Opening a new window") == (
        "Opening a new window"
    )
