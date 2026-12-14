import time

import pytest
from selenium.webdriver.common.by import By


@pytest.mark.experiment
@pytest.mark.parametrize("pause", [0, 3], ids=["no_wait", "sleep_3"])
def test_fixed_delay(driver, base_url, pause):
    driver.get(f"{base_url}/dynamic_loading/2")
    driver.find_element(By.CSS_SELECTOR, "#start button").click()
    if pause:
        time.sleep(pause)
    assert driver.find_element(By.ID, "finish").text == "Hello World!"
