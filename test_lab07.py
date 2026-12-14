from pathlib import Path
from urllib.parse import unquote, urlsplit
from uuid import uuid4

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.entry_ad import EntryAdPage

NOTIFICATION_MESSAGES = {
    "Action successful",
    "Action unsuccessful, please try again",
    "Action unsuccesful, please try again",
}


def test_upload_temporary_file(driver, wait, base_url, upload_dir):
    sample = upload_dir / f"variant-07-{uuid4().hex}.txt"
    sample.write_text("Test upload for variant 7\n", encoding="utf-8")
    driver.get(f"{base_url}/upload")
    driver.find_element(By.ID, "file-upload").send_keys(str(sample.resolve()))
    driver.find_element(By.ID, "file-submit").click()
    assert wait.until(EC.text_to_be_present_in_element((By.TAG_NAME, "h3"), "File Uploaded!"))
    uploaded = wait.until(EC.visibility_of_element_located((By.ID, "uploaded-files")))
    assert uploaded.text == sample.name


def test_download_to_empty_directory(driver, wait, base_url, download_dir):
    driver.get(f"{base_url}/download")
    assert not any(download_dir.iterdir())
    links = wait.until(EC.presence_of_all_elements_located(
        (By.CSS_SELECTOR, "#content .example a[href]")
    ))
    candidates = [
        (link, unquote(urlsplit(link.get_attribute("href")).path.split("/")[-1]))
        for link in links
        if "/download/" in urlsplit(link.get_attribute("href")).path
    ]
    assert candidates, "The stand did not offer any downloadable files"
    match = next(
        ((link, name) for link, name in candidates if name == "sample.txt"),
        next(
            ((link, name) for link, name in candidates if Path(name).suffix == ".txt"),
            candidates[0],
        ),
    )
    link, name = match
    link.click()
    target = download_dir / name
    def download_complete(_):
        try:
            return (
                target.is_file()
                and target.stat().st_size > 0
                and not any(download_dir.glob("*.crdownload"))
                and not any(download_dir.glob("*.part"))
            )
        except FileNotFoundError:
            return False

    assert WebDriverWait(driver, 45).until(
        download_complete, f"Download did not finish: {name}"
    )


def request_notification(driver, wait):
    document = driver.find_element(By.TAG_NAME, "html")
    trigger = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Click here")))
    trigger.click()
    wait.until(EC.staleness_of(document))
    flash = wait.until(EC.visibility_of_element_located((By.ID, "flash")))
    return flash.text.removesuffix("\u00d7").strip()


@pytest.mark.parametrize("round_number", range(1, 3), ids=["round-1", "round-2"])
def test_random_notification(driver, wait, base_url, record_property, round_number):
    driver.get(f"{base_url}/notification_message")
    message = request_notification(driver, wait)
    record_property(f"notification_{round_number}", message)
    assert message in NOTIFICATION_MESSAGES


def test_two_distinct_notification_outcomes(driver, wait, base_url, record_property):
    driver.get(f"{base_url}/notification_message")
    outcomes = set()
    for _ in range(20):
        message = request_notification(driver, wait)
        assert message in NOTIFICATION_MESSAGES
        outcomes.add(message.startswith("Action successful"))
        if len(outcomes) == 2:
            break
    record_property("notification_outcomes_seen", len(outcomes))
    assert len(outcomes) == 2, "Only one outcome observed in 20 attempts"


def test_entry_overlay_stays_closed_after_reload(driver, wait, base_url):
    page = EntryAdPage(driver, base_url, wait).open()
    assert page.title().casefold() == "this is a modal window"
    page.close().refresh()
    assert page.remains_hidden(), page.reload_details()
