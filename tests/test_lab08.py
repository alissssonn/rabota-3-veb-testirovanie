from decimal import Decimal
from urllib.parse import urljoin

import pytest
import requests
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

IMAGES = (By.CSS_SELECTOR, "#content .example img")
TABLE = "#table1"


def image_states(driver, wait, base_url):
    driver.get(f"{base_url}/broken_images")
    wait.until(EC.presence_of_all_elements_located(IMAGES))
    return wait.until(
        lambda browser: browser.execute_script(
            """
            const images = Array.from(document.querySelectorAll(arguments[0]));
            return images.length && images.every(image => image.complete)
                ? images.map(image => ({src: image.src, width: image.naturalWidth}))
                : null;
            """,
            IMAGES[1],
        )
    )


def test_image_loading_in_browser(driver, wait, base_url):
    states = image_states(driver, wait, base_url)
    assert len(states) == 3
    assert sum(image["width"] == 0 for image in states) == 2
    assert sum(image["width"] > 0 for image in states) == 1


def test_image_resource_http_status(driver, wait, base_url, timeout):
    states = image_states(driver, wait, base_url)
    for image in states:
        response = requests.get(urljoin(base_url, image["src"]), timeout=timeout)
        if image["width"] > 0:
            assert response.status_code == 200
            assert response.headers["Content-Type"].startswith("image/")
        else:
            assert response.status_code == 404 or (
                response.status_code == 200
                and not response.headers.get("Content-Type", "").startswith("image/")
            )


def test_refresh_invalidates_previous_element(driver, wait, base_url):
    driver.get(f"{base_url}/broken_images")
    old_image = wait.until(EC.presence_of_element_located(IMAGES))
    expected_src = old_image.get_attribute("src")
    driver.refresh()
    assert wait.until(EC.staleness_of(old_image))
    with pytest.raises(StaleElementReferenceException):
        old_image.get_attribute("src")
    new_image = wait.until(EC.presence_of_element_located(IMAGES))
    assert new_image.get_attribute("src") == expected_src


def test_dynamic_content_keeps_structure(driver, wait, base_url):
    driver.get(f"{base_url}/dynamic_content")
    selector = (By.CSS_SELECTOR, "#content > .row")
    before = wait.until(EC.presence_of_all_elements_located(selector))
    assert len(before) == 3
    document = driver.find_element(By.TAG_NAME, "html")
    driver.refresh()
    wait.until(EC.staleness_of(document))
    rows = wait.until(EC.presence_of_all_elements_located(selector))
    assert len(rows) == 3
    for row in rows:
        assert len(row.find_elements(By.TAG_NAME, "img")) == 1
        assert row.text.strip()


def table_rows(driver):
    return [
        [cell.text for cell in row.find_elements(By.TAG_NAME, "td")]
        for row in driver.find_elements(By.CSS_SELECTOR, f"{TABLE} tbody tr")
    ]


def test_table_cells_and_row_count(driver, base_url):
    driver.get(f"{base_url}/tables")
    rows = table_rows(driver)
    assert len(rows) == 4
    john = next(row for row in rows if row[:2] == ["Smith", "John"])
    assert john[2] == "jsmith@gmail.com"


def test_total_due(driver, base_url):
    driver.get(f"{base_url}/tables")
    due = [Decimal(row[3].removeprefix("$")) for row in table_rows(driver)]
    assert sum(due) == Decimal("251.00")


def test_table_sorted_by_last_name(driver, wait, base_url):
    driver.get(f"{base_url}/tables")
    expected = sorted(row[0] for row in table_rows(driver))
    assert len(expected) == 4

    heading = (By.CSS_SELECTOR, f"{TABLE} th:first-child")
    wait.until(EC.element_to_be_clickable(heading)).click()

    def sorted_rows(browser):
        try:
            last_names = [row[0] for row in table_rows(browser)]
        except StaleElementReferenceException:
            return False
        return last_names == expected

    assert wait.until(sorted_rows, f"Expected last names in ascending order: {expected}")
