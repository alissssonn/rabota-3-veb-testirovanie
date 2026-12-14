from selenium.webdriver.common.by import By


def test_stand_homepage(driver, base_url):
    driver.get(base_url)
    heading = driver.find_element(By.CSS_SELECTOR, "h1")
    assert "Welcome to the-internet" in heading.text
