import pytest
from selenium.webdriver import ActionChains, Keys
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select


@pytest.mark.parametrize("label,value", [("Option 1", "1"), ("Option 2", "2")])
def test_dropdown_options(driver, base_url, label, value):
    driver.get(f"{base_url}/dropdown")
    select = Select(driver.find_element(By.ID, "dropdown"))
    select.select_by_visible_text(label)
    option = select.first_selected_option
    assert option.text == label
    assert option.get_attribute("value") == value


def test_disabled_dropdown_placeholder(driver, base_url):
    driver.get(f"{base_url}/dropdown")
    select = Select(driver.find_element(By.ID, "dropdown"))
    placeholder = select.first_selected_option
    assert placeholder.text == "Please select an option"
    assert not placeholder.is_enabled()
    select.select_by_value("2")
    with pytest.raises(NotImplementedError):
        select.select_by_visible_text(placeholder.text)
    assert select.first_selected_option.get_attribute("value") == "2"


@pytest.mark.parametrize("index", [1, 2, 3])
def test_hover(driver, wait, base_url, index):
    driver.get(f"{base_url}/hovers")
    wait.until(
        lambda browser: browser.execute_script(
            """
            const avatars = [...document.querySelectorAll('.figure img')];
            return avatars.length === 3 && avatars.every(
                image => image.complete && image.naturalWidth > 0
            );
            """
        ),
        "Avatar sizes did not become available",
    )
    card = driver.find_elements(By.CLASS_NAME, "figure")[index - 1]
    avatar = card.find_element(By.TAG_NAME, "img")
    caption = card.find_element(By.TAG_NAME, "h5")
    assert not caption.is_displayed()
    ActionChains(driver).move_to_element(avatar).perform()
    assert wait.until(EC.visibility_of(caption)).text == f"name: user{index}"


@pytest.mark.parametrize("key,expected", [
    (Keys.ESCAPE, "ESCAPE"),
    (Keys.TAB, "TAB"),
    ("a", "A"),
    (Keys.ARROW_LEFT, "LEFT"),
    (Keys.ARROW_RIGHT, "RIGHT"),
    (Keys.BACKSPACE, "BACK_SPACE"),
])
def test_key_feedback(driver, wait, base_url, key, expected):
    driver.get(f"{base_url}/key_presses")
    target = wait.until(EC.element_to_be_clickable((By.ID, "target")))
    target.send_keys(key)
    labels = {expected, f"ARROW{expected}"}
    expected_results = {f"YOU_ENTERED:_{label}" for label in labels}

    def feedback_matches(browser):
        try:
            actual = browser.find_element(By.ID, "result").text.upper().replace(" ", "_")
        except StaleElementReferenceException:
            return False
        return actual in expected_results

    assert wait.until(feedback_matches), f"Expected key feedback for {expected}"


@pytest.mark.parametrize("value", ["123", "-42"])
def test_numeric_input(driver, base_url, value):
    driver.get(f"{base_url}/inputs")
    field = driver.find_element(By.CSS_SELECTOR, "input[type=number]")
    field.send_keys(value)
    assert field.get_property("value") == value


def test_numeric_input_rejects_letters(driver, base_url):
    driver.get(f"{base_url}/inputs")
    field = driver.find_element(By.CSS_SELECTOR, "input[type=number]")
    field.send_keys("abc")
    assert field.get_property("value") == ""


def test_slider(driver, base_url):
    driver.get(f"{base_url}/horizontal_slider")
    slider = driver.find_element(By.CSS_SELECTOR, "input[type=range]")
    slider.send_keys(Keys.END, Keys.ARROW_LEFT, Keys.ARROW_LEFT)
    assert float(driver.find_element(By.ID, "range").text) == 4.0
    assert float(slider.get_property("value")) == 4.0


def test_drag_and_drop(driver, wait, base_url, record_property):
    driver.get(f"{base_url}/drag_and_drop")
    source = wait.until(EC.element_to_be_clickable((By.ID, "column-a")))
    target = wait.until(EC.visibility_of_element_located((By.ID, "column-b")))
    assert [source.text, target.text] == ["A", "B"]
    actual_browser = driver.capabilities["browserName"]
    record_property("drag_browser", actual_browser)
    if actual_browser == "chrome":
        ActionChains(driver).drag_and_drop(source, target).perform()
        assert wait.until(
            lambda browser: [
                browser.find_element(By.ID, "column-a").text,
                browser.find_element(By.ID, "column-b").text,
            ] == ["B", "A"]
        )
        return

    driver.execute_script(
        """
        const target = arguments[0];
        window.__testDragEvents = [];
        for (const name of ['dragstart', 'dragover', 'drop', 'dragend']) {
            document.addEventListener(name, event => {
                if (name !== 'dragover' || target.contains(event.target)) {
                    const last = window.__testDragEvents.at(-1);
                    if (last !== name) window.__testDragEvents.push(name);
                }
            }, {capture: true, passive: true});
        }
        """,
        target,
    )
    try:
        try:
            actions = ActionChains(driver)
            actions.move_to_element(source).click_and_hold().move_by_offset(12, 0)
            actions.move_to_element(target).move_by_offset(2, 0).perform()
            wait.until(lambda browser: browser.execute_script(
                "return window.__testDragEvents.includes('dragover');"
            ))
        finally:
            # Release the pointer only after the browser reports a drag over B.
            ActionChains(driver).release().perform()

        assert wait.until(
            lambda browser: [
                browser.find_element(By.ID, "column-a").text,
                browser.find_element(By.ID, "column-b").text,
            ] == ["B", "A"]
        )
    except TimeoutException as error:
        events = driver.execute_script("return window.__testDragEvents;")
        raise AssertionError(f"Drag A to B did not complete. Observed events: {events}") from error
